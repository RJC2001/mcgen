"""Block states, families of blocks and the rules by which blocks join and hold."""

from __future__ import annotations

from functools import lru_cache
from typing import NamedTuple

SIDES = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
FACES = {**SIDES, "up": (0, 1, 0), "down": (0, -1, 0)}
OPPOSITE = {"north": "south", "south": "north", "west": "east", "east": "west", "up": "down", "down": "up"}
CLOCKWISE = {"north": "east", "east": "south", "south": "west", "west": "north"}
COUNTER = {v: k for k, v in CLOCKWISE.items()}


class State(NamedTuple):
    name: str
    props: tuple = ()

    def get(self, key: str, default: str = "") -> str:
        for k, v in self.props:
            if k == key:
                return v
        return default

    def with_(self, **changes) -> "State":
        props = dict(self.props)
        props.update({k: str(v).lower() for k, v in changes.items()})
        return State(self.name, tuple(sorted(props.items())))

    def __str__(self) -> str:
        return self.name + ("[" + ",".join(f"{k}={v}" for k, v in self.props) + "]" if self.props else "")


@lru_cache(maxsize=None)
def parse(text: str) -> State:
    """``oak_stairs[facing=north]`` as a state."""
    name, _, rest = text.partition("[")
    props = [p.split("=") for p in rest.rstrip("]").split(",")] if rest else []
    return State(name, tuple(sorted((k.strip(), v.strip()) for k, v in props)))


AIR = State("air")

# ---------------------------------------------------------------------------
# families
# ---------------------------------------------------------------------------
WOODS = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak",
         "bamboo", "crimson", "warped", "poplar")
_STEMS = {"stone_bricks": "stone_brick", "bricks": "brick", "quartz_block": "quartz",
          "purpur_block": "purpur", "deepslate_tiles": "deepslate_tile", "resin_bricks": "resin_brick"}


def _stem(block: str) -> str:
    if block in WOODS:
        return block
    if block in _STEMS:
        return _STEMS[block]
    return block[:-1] if block.endswith("_bricks") else block


def full(material: str) -> str:
    return material + "_planks" if material in WOODS else material


def stairs(material: str) -> str:
    return _stem(material) + "_stairs"


def slab(material: str) -> str:
    return _stem(material) + "_slab"


def wall(material: str) -> str:
    return _stem(material) + "_wall"


def log(wood: str) -> str:
    return {"crimson": "crimson_stem", "warped": "warped_stem", "bamboo": "bamboo_block"}.get(wood, wood + "_log")


def stripped(wood: str) -> str:
    return "stripped_" + log(wood)


def leaves(wood: str) -> str:
    return {"crimson": "nether_wart_block", "warped": "warped_wart_block",
            "bamboo": "jungle_leaves", "poplar": "orange_poplar_leaves"}.get(wood, wood + "_leaves")


# ---------------------------------------------------------------------------
# shapes
# ---------------------------------------------------------------------------
FLOWERS = {"dandelion", "poppy", "blue_orchid", "allium", "azure_bluet", "oxeye_daisy", "cornflower",
           "lily_of_the_valley", "torchflower", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip",
           "closed_eyeblossom", "open_eyeblossom", "wither_rose"}
PLANTS = FLOWERS | {"short_grass", "fern", "dead_bush", "brown_mushroom", "red_mushroom", "crimson_roots",
                    "warped_roots", "crimson_fungus", "warped_fungus", "nether_sprouts", "sweet_berry_bush",
                    "pink_petals", "azalea", "flowering_azalea", "tall_grass", "large_fern", "rose_bush",
                    "peony", "lilac", "sunflower", "oak_sapling", "spruce_sapling", "birch_sapling",
                    "cherry_sapling", "wheat", "carrots", "potatoes", "beetroots", "nether_wart", "bush",
                    "sugar_cane", "bamboo", "cactus", "seagrass", "pumpkin_stem", "melon_stem", "firefly_bush", "red_shrub"}
THIN = PLANTS | {
    "air", "water", "lava", "torch", "wall_torch", "soul_torch", "soul_wall_torch", "redstone_torch",
    "redstone_wall_torch", "lantern", "soul_lantern", "chain", "campfire", "soul_campfire", "ladder",
    "vine", "cobweb", "chest", "trapped_chest", "ender_chest", "brewing_stand", "enchanting_table",
    "lectern", "grindstone", "stonecutter", "bell", "hopper", "cauldron", "water_cauldron",
    "lava_cauldron", "powder_snow_cauldron", "composter", "anvil", "chipped_anvil", "damaged_anvil",
    "dirt_path", "farmland", "snow", "lily_pad", "end_rod", "lightning_rod", "conduit", "sea_pickle",
    "pointed_dripstone", "sulfur_spike", "rail", "powered_rail", "scaffolding", "decorated_pot", "flower_pot", "cake",
    "iron_bars", "glass_pane", "sniffer_egg", "turtle_egg", "dragon_egg", "bamboo", "lever", "tripwire_hook",
    "moss_carpet", "pale_moss_carpet", "pale_hanging_moss", "glow_lichen", "hanging_roots", "spore_blossom",
    "big_dripleaf", "small_dripleaf_plant", "cave_vines", "cave_vines_plant", "weeping_vines",
    "weeping_vines_plant", "twisting_vines", "twisting_vines_plant", "honey_block", "candle", "nether_portal",
    "end_portal_frame", "daylight_detector", "amethyst_cluster", "large_amethyst_bud", "sculk_vein",
    "sculk_sensor", "sculk_shrieker", "chorus_plant", "chorus_flower", "structure_void", "kelp", "kelp_plant",
    "heavy_core", "string", "cocoa", "tripwire", "repeater", "piston_head", "frogspawn", "fire", "soul_fire"}
THIN_ENDS = ("_stairs", "_slab", "_fence", "_fence_gate", "_wall", "_door", "_trapdoor", "_pane", "_carpet",
             "_button", "_pressure_plate", "_sign", "_banner", "_candle", "_bed", "_head", "_skull",
             "_coral", "_coral_fan", "_coral_wall_fan")


@lru_cache(maxsize=None)
def is_full(name: str) -> bool:
    """Whether the block fills its cube."""
    return not (name in THIN or name.endswith(THIN_ENDS) or name.startswith("potted_"))


@lru_cache(maxsize=None)
def sturdy(state: State, face: str) -> bool:
    """Whether things can be fixed to that face."""
    name = state.name
    if name.endswith("_leaves"):
        return False
    if is_full(name):
        return True
    if name.endswith("_stairs"):
        half = state.get("half", "bottom")
        if face in ("up", "down"):
            return (face == "up") == (half == "top")
        return face == state.get("facing", "north") and not state.get("shape", "straight").startswith("outer")
    if name.endswith("_slab"):
        kind = state.get("type", "bottom")
        return kind == "double" or (kind == "top" and face == "up") or (kind == "bottom" and face == "down")
    if name.endswith("_trapdoor"):
        if state.get("open", "false") == "true":
            return face == OPPOSITE[state.get("facing", "north")]
        return (face == "up") == (state.get("half", "bottom") == "top") and face in ("up", "down")
    if name.endswith("_door"):
        return state.get("open", "false") == "false" and face == OPPOSITE[state.get("facing", "north")]
    return name in ("composter", "hopper") and face == "down"


def holds_middle(state: State, face: str) -> bool:
    """Whether a lantern or a torch can rest on (or hang from) the middle of that face."""
    name = state.name
    if sturdy(state, face) or name.endswith(("_fence", "_wall")):
        return True
    return name in ("chain",) and state.get("axis", "y") == "y" or name in ("end_rod", "hopper")


def _joins(name: str) -> bool:
    return (is_full(name) or name == "composter") and name != "cocoa" and not name.endswith("_leaves") and name not in (
        "pumpkin", "carved_pumpkin", "jack_o_lantern", "melon", "barrier")


def is_fence(name: str) -> bool:
    return name.endswith("_fence")


def is_pane(name: str) -> bool:
    return name.endswith("_pane") or name == "iron_bars"


def is_wall(name: str) -> bool:
    return name.endswith("_wall")


def _gate_across(state: State, side: str) -> bool:
    if not state.name.endswith("_fence_gate"):
        return False
    along = state.get("facing", "north") in ("north", "south")
    return along == (side in ("east", "west"))


def _meets(state: State, other: State, side: str) -> bool:
    """Whether the fence, pane or wall ``state`` reaches out to ``other`` on that side."""
    name, near = state.name, other.name
    solid = _joins(near) or (near.endswith(("_stairs", "_slab", "_door", "_trapdoor")) and sturdy(other, OPPOSITE[side]))
    if is_fence(name):
        same = is_fence(near) and (name == "nether_brick_fence") == (near == "nether_brick_fence")
        return solid or same or _gate_across(other, side)
    if is_pane(name):
        return solid or is_pane(near) or is_wall(near)
    return solid or is_wall(near) or is_pane(near) or _gate_across(other, side)


def _stair_shape(cells, pos, state: State) -> str:
    facing, half = state.get("facing", "north"), state.get("half", "bottom")

    def at(side: str) -> State | None:
        dx, _, dz = SIDES[side]
        near = cells.get((pos[0] + dx, pos[1], pos[2] + dz))
        if near is not None and near.name.endswith("_stairs") and near.get("half", "bottom") == half:
            return near
        return None

    def free(side: str) -> bool:
        near = at(side)
        return near is None or near.get("facing", "north") != facing

    behind = at(facing)
    if behind is not None:
        turn = behind.get("facing", "north")
        if turn not in (facing, OPPOSITE[facing]) and free(OPPOSITE[turn]):
            return "outer_left" if turn == COUNTER[facing] else "outer_right"
    front = at(OPPOSITE[facing])
    if front is not None:
        turn = front.get("facing", "north")
        if turn not in (facing, OPPOSITE[facing]) and free(turn):
            return "inner_left" if turn == COUNTER[facing] else "inner_right"
    return "straight"


def join(cells: dict) -> None:
    """Gives stairs, fences, panes and walls the shape the game would give them."""
    for pos, state in list(cells.items()):
        if state.name.endswith("_stairs"):
            cells[pos] = state.with_(shape=_stair_shape(cells, pos, state))
    for pos, state in list(cells.items()):
        name = state.name
        if name.endswith("campfire"):
            below = cells.get((pos[0], pos[1] - 1, pos[2]), AIR).name
            cells[pos] = state.with_(signal_fire=below == "hay_block")
        if not (is_fence(name) or is_pane(name) or is_wall(name)):
            continue
        x, y, z = pos
        met = {side: _meets(state, cells.get((x + dx, y, z + dz), AIR), side)
               for side, (dx, _, dz) in SIDES.items()}
        if not is_wall(name):
            cells[pos] = state.with_(**met)
            continue
        above = cells.get((x, y + 1, z), AIR)
        covered = sturdy(above, "down")
        high = {}
        for side, on in met.items():
            tall = covered or (is_wall(above.name) and _meets(
                above, cells.get((x + SIDES[side][0], y + 1, z + SIDES[side][2]), AIR), side))
            high[side] = "none" if not on else "tall" if tall else "low"
        straight = met["north"] == met["south"] and met["east"] == met["west"] and any(met.values())
        post = not straight or (above.name != "air" and not covered)
        cells[pos] = state.with_(up=post, **high)


# ---------------------------------------------------------------------------
# what needs a hold
# ---------------------------------------------------------------------------
SOIL = {"grass_block", "dirt", "podzol", "coarse_dirt", "mycelium", "rooted_dirt", "moss_block",
        "pale_moss_block", "mud", "muddy_mangrove_roots", "farmland"}
SAND = {"sand", "red_sand", "suspicious_sand"}
NYLIUM = {"crimson_nylium", "warped_nylium", "soul_soil"}
FALLING = SAND | {"gravel", "anvil", "chipped_anvil", "damaged_anvil"}


# Blocks that take on water when a structure is loaded where water was, and what
# may stand in a dry room below the water instead.
DRY = {"lantern": "ochre_froglight", "soul_lantern": "pearlescent_froglight", "chest": "barrel", "trapped_chest": "barrel",
       "campfire": "furnace", "candle": "", "ladder": "", "iron_bars": "iron_block", "decorated_pot": "flower_pot", "end_rod": "sea_lantern",
       "lightning_rod": "", "glass_pane": "glass", "chain": "", "rail": "", "hanging_roots": "", "scaffolding": "oak_planks"}
_WOODS = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak", "crimson", "warped", "bamboo", "poplar")


def dry(state: State) -> State | None:
    """What to put instead of a block that water could seep in through; None if it is tight."""
    name = state.name
    if state.get("waterlogged") == "true":
        return None
    if name in DRY:
        if name in ("chest", "trapped_chest"):
            return State("barrel", (("facing", state.get("facing", "up")), ("open", "false")))
        return State(DRY[name] or "air")
    if name.endswith(("_stairs", "_slab", "_wall")):
        stuff = name.rsplit("_", 1)[0]
        return State(stuff + "s" if stuff.endswith(("brick", "tile")) else stuff + "_block" if stuff in ("quartz", "purpur") else full(stuff))
    if name.endswith("_fence"):
        return State(name[:-6] + "_planks" if name[:-6] in _WOODS else full(name[:-6]))
    if name.endswith("_glass_pane"):
        return State(name[:-5])
    if name.endswith(("_trapdoor", "_candle", "_sign", "_head", "_skull", "_leaves", "_chain")):
        return State("air")
    return None


def held(cells: dict, pos: tuple) -> bool:
    """Whether the block would stay where it is once it is in the game."""
    state = cells[pos]
    name = state.name
    x, y, z = pos

    def at(dx: int, dy: int, dz: int) -> State:
        return cells.get((x + dx, y + dy, z + dz), AIR)

    def side(way: str) -> State:
        return at(*FACES[way])

    below = at(0, -1, 0)
    facing = state.get("facing", "north")
    if name in PLANTS or name == "small_dripleaf_plant":
        if state.get("half") == "upper":
            return below.name == name
        if state.get("half") == "lower" and at(0, 1, 0).name != name:
            return False
        if name in ("wheat", "carrots", "potatoes", "beetroots", "pumpkin_stem", "melon_stem"):
            return below.name == "farmland"
        if name == "nether_wart":
            return below.name == "soul_sand"
        if name == "sugar_cane":
            if below.name == name:
                return True
            near = any(cells.get((x + dx, y - 1, z + dz), AIR).name in ("water", "frosted_ice")
                       for dx, _, dz in SIDES.values())
            return below.name in SOIL | SAND and near
        if name == "bamboo":
            return below.name in SOIL | SAND | {"bamboo", "gravel"}
        if name == "cactus":
            clear = all(side(s).name == "air" or side(s).name in PLANTS - {"cactus"} for s in SIDES)
            return below.name in SAND | {"cactus"} and clear
        if name == "seagrass":
            return is_full(below.name)
        if name == "dead_bush":
            return below.name in SOIL | SAND or "terracotta" in below.name
        if name in ("crimson_roots", "warped_roots", "crimson_fungus", "warped_fungus", "nether_sprouts"):
            return below.name in SOIL | NYLIUM
        if name in ("brown_mushroom", "red_mushroom"):
            return below.name in {"podzol", "mycelium"} | NYLIUM - {"soul_soil"}
        if name == "wither_rose":
            return below.name in SOIL | {"soul_sand", "soul_soil", "netherrack"}
        return below.name in SOIL
    if name in ("torch", "soul_torch", "redstone_torch"):
        return holds_middle(below, "up")
    if name.endswith("wall_torch") or name == "ladder" or name in ("tripwire_hook",):
        return sturdy(side(OPPOSITE[facing]), facing)
    if name.endswith("_wall_sign") and "hanging" not in name or name.endswith("_wall_banner"):
        return side(OPPOSITE[facing]).name not in ("air", "water")
    if name in ("lantern", "soul_lantern"):
        return holds_middle(at(0, 1, 0), "down") if state.get("hanging") == "true" else holds_middle(below, "up")
    if name.endswith("_door"):
        if state.get("half", "lower") == "upper":
            return below.name == name
        return sturdy(below, "up") and at(0, 1, 0).name == name
    if name.endswith("_bed"):
        way = facing if state.get("part", "foot") == "foot" else OPPOSITE[facing]
        return side(way).name == name
    if name.endswith("_carpet"):
        return below.name != "air"
    if name in ("lever",) or name.endswith("_button"):
        face = state.get("face", "wall")
        if face == "wall":
            return sturdy(side(OPPOSITE[facing]), facing)
        return sturdy(below, "up") if face == "floor" else sturdy(at(0, 1, 0), "down")
    if name.endswith("_pressure_plate"):
        return sturdy(below, "up") or is_fence(below.name) or is_wall(below.name)
    if name in ("rail", "powered_rail"):
        return sturdy(below, "up")
    if name == "snow":
        return sturdy(below, "up") and below.name not in ("ice", "packed_ice") or below.name.endswith("_leaves")
    if name.endswith("_sign") and "hanging" not in name or name.endswith("_banner"):
        return below.name not in ("air", "water")
    if name == "candle" or name.endswith("_candle"):
        return holds_middle(below, "up")
    if name == "cocoa":
        return "jungle" in side(facing).name
    if name == "vine":
        # One that only hangs from the vine above is lost when a structure is placed, and so is one on mud.
        return any(state.get(s) == "true" and is_full(side(s).name) and side(s).name not in ("mud", "soul_sand") for s in SIDES)
    if name in ("pointed_dripstone", "sulfur_spike"):
        up = state.get("vertical_direction", "up") == "up"
        near = below if up else at(0, 1, 0)
        return near.name == name or sturdy(near, "up" if up else "down")
    if name == "lily_pad":
        return below.name == "water"
    if name in ("bell",):
        where = state.get("attachment", "floor")
        if where == "ceiling":
            return holds_middle(at(0, 1, 0), "down")
        return sturdy(below, "up") if where == "floor" else sturdy(side(facing), OPPOSITE[facing])
    if name == "pale_hanging_moss" or name in ("weeping_vines", "weeping_vines_plant", "hanging_roots",
                                               "cave_vines", "cave_vines_plant", "spore_blossom"):
        above = at(0, 1, 0)
        return above.name.startswith(name.replace("_plant", "")) or sturdy(above, "down") or \
            (name == "pale_hanging_moss" and above.name.endswith("_leaves"))
    if name in ("twisting_vines", "twisting_vines_plant"):
        return below.name.startswith("twisting_vines") or sturdy(below, "up")
    if name in ("amethyst_cluster", "large_amethyst_bud"):
        return sturdy(side(OPPOSITE[state.get("facing", "up")]), state.get("facing", "up"))
    if name.endswith(("_coral", "_coral_fan")) or name == "sea_pickle":
        return sturdy(below, "up")
    if name in FALLING:
        if (x, y - 1, z) not in cells:     # nothing was built there, so the world is
            return True
        return below.name not in ("air", "water", "lava") and below.name not in PLANTS
    return True


# ---------------------------------------------------------------------------
# materials that come in stairs, slabs and walls
# ---------------------------------------------------------------------------
WITH_STAIRS = set(WOODS) | {
    "waxed_cut_copper", "waxed_exposed_cut_copper", "waxed_weathered_cut_copper", "waxed_oxidized_cut_copper",
    "bamboo_mosaic", "stone", "cobblestone", "mossy_cobblestone", "stone_bricks", "mossy_stone_bricks", "granite",
    "polished_granite", "diorite", "polished_diorite", "andesite", "polished_andesite", "bricks", "mud_bricks",
    "sandstone", "smooth_sandstone", "red_sandstone", "smooth_red_sandstone", "prismarine",
    "prismarine_bricks", "dark_prismarine", "nether_bricks", "red_nether_bricks", "blackstone",
    "polished_blackstone", "polished_blackstone_bricks", "quartz_block", "smooth_quartz", "purpur_block",
    "end_stone_bricks", "cobbled_deepslate", "polished_deepslate", "deepslate_bricks", "deepslate_tiles",
    "tuff", "polished_tuff", "tuff_bricks", "resin_bricks", "sulfur", "sulfur_bricks", "polished_sulfur", "cinnabar", "cinnabar_bricks", "polished_cinnabar",
    "packed_ice_bricks", "snow_bricks", "polished_calcite", "polished_calcite_bricks"}
WITH_WALL = {
    "cobblestone", "mossy_cobblestone", "stone_bricks", "mossy_stone_bricks", "granite", "diorite", "andesite",
    "bricks", "mud_bricks", "sandstone", "red_sandstone", "prismarine", "nether_bricks", "red_nether_bricks",
    "blackstone", "polished_blackstone", "polished_blackstone_bricks", "end_stone_bricks",
    "cobbled_deepslate", "polished_deepslate", "deepslate_bricks", "deepslate_tiles", "tuff",
    "polished_tuff", "tuff_bricks", "resin_bricks"}
_NEAREST_WALL = {"polished_diorite": "diorite", "polished_andesite": "andesite", "polished_granite": "granite",
                 "smooth_sandstone": "sandstone", "smooth_red_sandstone": "red_sandstone",
                 "prismarine_bricks": "prismarine", "dark_prismarine": "prismarine",
                 "purpur_block": "end_stone_bricks", "packed_mud": "mud_bricks", "moss_block": "mossy_cobblestone"}


def fence_of(material: str) -> str:
    """The thin post of a material: a fence of wood, a wall of anything else."""
    if material in WOODS:
        return material + "_fence"
    return wall(material if material in WITH_WALL else _NEAREST_WALL.get(material, "cobblestone"))
