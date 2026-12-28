"""Cities and labyrinths larger than one structure can be.

A city is a set of lots of 32 by 32 blocks with a street between them; every
lot goes to a file of its own, all of them in one folder.  One more file,
``start``, holds a row of command blocks that puts the others in their places.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from . import blocks as B
from .armada import FLEETS, gather
from .blocks import AIR, State
from .build import Build
from .kindred import FOLK
from .kindred import begin as _dress
from .kinds import KINDS, ORDER, kind
from .kit import flag
from .parts import lamp_post, plant, tree
from .places import LAND, NETHER
from .realms import LOOKS, _begin, roof
from .shapes import sign, waves
from .styles import STYLES
from .water import boat, sea_plant
from .works import sliding_gate

LOT = 32
SIDE = {"small": 2, "medium": 3, "large": 4}
RISE = 24                              # how high a city in the sky floats


@dataclass(frozen=True)
class Plan:
    """What a city is made of."""
    era: str = ""                      # whose buildings stand there
    more: tuple = ()                   # other kinds between them
    heart: tuple = ()                  # what stands in the middle
    wall: bool = False
    way: str = "land"                  # land, sky, water, sea, maze or tomb
    street: str = ""                   # asphalt, or the stone of the style


PLANS = {
    "market_town": Plan("medieval", ("farm", "orchard", "pumpkin_patch", "well", "apiary", "hay_field", "hay_cart"), ("market", "village_square", "town_hall")),
    "royal_city": Plan("sword", ("market", "inn", "blacksmith", "bakery", "fountain", "cottage", "tavern"), ("castle", "royal_palace", "keep"), True),
    "elf_city": Plan("elves", ("fountain", "garden", "lantern_tree", "topiary"), ("elf_palace", "elf_council")),
    "dwarf_city": Plan("dwarves", ("smelter", "treasure_hoard", "statue"), ("dwarf_throne", "great_forge"), True),
    "dead_city": Plan("necropolis", ("graveyard", "monolith", "dead_grove"), ("necro_castle", "black_pyramid"), True),
    "demon_city": Plan("inferno", ("lava_pool", "portal", "monolith"), ("infernal_fortress",), True),
    "horde_camp": Plan("orcs", ("camp", "war_camp", "treasure_hoard"), ("orc_fort", "fighting_pit"), True),
    "marsh_town": Plan("marsh", ("bog", "camp", "learning_stone"), ("mud_fort",)),
    "sultan_city": Plan("arabia", ("fountain", "garden", "statue", "camp"), ("sultan_palace", "bazaar"), True),
    "ancient_city": Plan("ancient", ("statue", "fountain", "monolith", "garden"), ("colosseum", "temple", "pyramid"), True),
    "emperor_city": Plan("orient", ("tea_garden", "swan_pond", "rice_paddies", "lantern_tree"), ("shogun_castle", "east_hall"), True),
    "viking_town": Plan("viking", ("camp", "hay_field", "well"), ("longhouse", "north_hall"), True),
    "cowboy_town": Plan("west", ("stable", "well", "hay_cart", "water_tank"), ("saloon", "west_hall")),
    "fairy_kingdom": Plan("fairy", ("carousel", "flower_field", "giant_vegetables", "rainbow"), ("fairy_castle",)),
    "cursed_town": Plan("gothic", ("graveyard", "dead_grove", "portal"), ("vampire_castle", "gothic_cathedral"), True),
    "steam_city": Plan("steam", ("locomotive", "hourglass", "smelter"), ("steam_factory", "clock_tower"), street="stone"),
    "factory_city": Plan("diesel", ("truck", "locomotive", "dump_truck"), ("foundry", "deco_tower"), street="asphalt"),
    "metropolis": Plan("modern", ("car", "bus", "taxi", "police_car", "fountain", "garden", "playground", "truck"), ("skyscraper",), street="asphalt"),
    "neon_city": Plan("cyber", ("race_car", "motorcycle", "lamp_board", "taxi"), ("neon_tower", "megablock"), street="asphalt"),
    "garden_city": Plan("solar", ("bicycle", "vertical_farm", "greenhouse", "herb_garden", "flower_field"), ("vertical_forest",), street="stone"),
    "survivor_town": Plan("wasteland", ("camp", "monster_truck", "dead_grove", "refugee_camp"), ("survivor_tower",), True, street="asphalt"),
    "space_colony": Plan("future", ("space_shuttle", "vertical_farm", "crater", "crystal_field"), ("moon_base", "habitat_dome"), street="stone"),
    "alien_city": Plan("alien", ("crater", "crystal_field", "alien_plants", "ufo"), ("star_temple", "orb_colony", "gate_of_stars")),
    "swarm_city": Plan("swarm", ("termite_mounds", "apiary", "bog"), ("queen_chamber", "termite_spire")),
    "living_city": Plan("living", ("fossil", "giant_skull", "bog"), ("beating_heart", "thinking_house")),
    "whisper_city": Plan("whispers", ("sculk_rift", "monolith", "dead_grove"), ("whisper_cathedral", "chained_orb", "sleeping_god"), True),
    "spore_city": Plan("spores", ("big_mushrooms", "mushroom_farm", "mushroom_house"), ("toadstool_palace", "spore_chimney")),
    "arcane_city": Plan("arcane", ("crystal_field", "wizard_tower", "elemental_altar", "learning_stone", "singing_flowers"), ("crystal_palace", "summoning_circle", "ringed_spire")),
    "dream_city": Plan("dreams", ("piano", "carousel", "candy_field", "rainbow"), ("endless_stairs", "moon_house")),
    "element_city": Plan("elements", ("geyser", "elemental_altar", "waterfall"), ("sun_temple", "storm_spire", "flame_palace", "ice_palace")),
    **{key: Plan(way="fleet") for key in FLEETS},
    "sky_city": Plan("clouds", ("fountain", "statue", "crystal_pond"), ("cloud_castle", "sky_temple"), way="sky"),
    "sky_islands": Plan("", ("elf_house", "tree_house", "wizard_tower", "windmill", "mill", "cottage", "grove", "pond", "waterfall", "balloon", "airship", "great_tree", "elf_airship", "shrine",
                             "mushroom_house", "observatory", "flower_hill", "crystal_field", "apiary", "giant_vegetables"), way="sky"),
    "canal_city": Plan("medieval", ("fountain", "garden", "tea_house", "statue", "pavilion", "sea_home", "sea_shop"), ("market", "guildhall"), way="water"),
    "pirate_haven": Plan("pirate", ("camp", "treasure_hoard", "tavern", "warehouse"), ("cannon_fort", "hull_tavern"), way="water"),
    "sea_city": Plan("", ("sea_dome", "sea_base", "mermaid_palace", "sunken_temple", "coral_reef", "kelp_forest", "giant_shell", "sunken_statue", "sea_vents", "octopus", "jellyfish", "sunken_village"), way="sea"),
    "labyrinth": Plan(way="maze"), "hedge_labyrinth": Plan(way="maze"), "catacombs": Plan(way="tomb"),
    "fun_park": Plan("", ("carousel", "roller_coaster", "playground", "maze", "balloon", "arena", "shooting_range", "fortune_wheel", "lamp_board", "firework_show", "swan_pond", "giant_item",
                          "chessboard", "topiary", "piano", "rainbow", "lantern_tree", "pavilion", "music_box", "giant_vegetables", "hourglass", "magic_hut", "race_car"), ("carousel", "roller_coaster"), street="stone"),
}


def pool(plan: Plan, biome: str) -> list[str]:
    """The kinds of the city that suit the biome."""
    place = "seabed" if plan.way == "sea" else "ground"
    keys = (*ORDER.get(plan.era, ()), *plan.more)
    sky = ("plains", "forest", "cherry", "mountains")          # an island brings its own land along
    return [k for k in dict.fromkeys(keys) if k in KINDS and KINDS[k].place == place and (
        biome in KINDS[k].biomes or plan.way in ("sky", "water") and set(KINDS[k].biomes) & set(sky + ("beach",)))]


def suits(key: str) -> tuple:
    plan = PLANS[key]
    if plan.way in ("sky", "fleet"):
        return (*LAND, "end")
    if plan.way == "water":
        return ("ocean", "beach", "swamp", "mangrove")
    if plan.way == "sea":
        return ("ocean",)
    if key == "hedge_labyrinth":
        return tuple(b for b in LAND if b not in ("desert", "badlands", "mushroom", "beach"))
    if plan.way in ("maze", "tomb"):
        return (*LAND, *NETHER, "end", "deep_dark")
    return tuple(b for b in STYLES if not STYLES[b].like and len(pool(plan, b)) >= 9)


# ---------------------------------------------------------------------------
# the lots
# ---------------------------------------------------------------------------
class City:
    def __init__(self, key: str, config, seed: int):
        self.key, self.plan, self.c, self.rng = key, PLANS[key], config, random.Random(seed)
        self.n = SIDE[config.size]
        style = STYLES[config.biome]
        if self.plan.way in ("sky", "water") and not style.plants:
            style = STYLES["plains"] if self.plan.way == "sky" and config.biome != "end" else style
        self.b = Build(style, self.rng, config.size, config.loot == "yes")
        self.look = _begin(self.b, self.plan.era) if self.plan.era in LOOKS else None
        if self.plan.era in FOLK:
            _dress(self.b, self.plan.era)
        self.home = style.key if self.plan.way != "water" else {"ocean": "beach", "warm_ocean": "beach", "frozen_ocean": "snowy"}.get(style.key, style.key)
        self.m = 8 if self.plan.wall else 0
        self.whole = self.n * LOT + 2 * self.m
        self.keys = pool(self.plan, self.home) or pool(self.plan, "plains")
        self.bag: list = []
        self.over: set = set()         # what was too big
        self.hidden: set = set()       # what the preview leaves out
        self.cross = self.m + (self.n // 2) * LOT              # where the two main streets meet

    # -- buildings -------------------------------------------------------------
    def make(self, key: str, sizes, w: int, d: int, h: int = 31):
        from .generator import Config, TooBig, generate
        biomes = KINDS[key].biomes
        biome = self.c.biome if self.c.biome in biomes else self.home if self.home in biomes else next((b for b in ("plains", "cherry", "forest", "beach") if b in biomes), biomes[0])
        for size in sizes:
            if (key, size, w) in self.over:
                continue
            try:
                s = generate(Config(kind=key, biome=biome, size=size, wear=self.c.wear, loot=self.c.loot, cellar="no", redstone=self.c.redstone, gadget="no"), self.rng.randrange(2 ** 32), (w, h, d))
            except TooBig:
                self.over.add((key, size, w))
                continue
            if s.size[0] <= w and s.size[2] <= d and s.size[1] <= h:
                return s
        return None

    def next(self, sizes, w: int, d: int, h: int = 31, tries: int = 8):
        """Another building that has not been there lately."""
        for _ in range(tries):
            if not self.bag:
                self.bag = list(self.keys)
                self.rng.shuffle(self.bag)
            if (s := self.make(self.bag.pop(), sizes, w, d, h)) is not None:
                return s
        return None

    def put(self, s, x0: int, z0: int, x1: int, z1: int, y: int = 0) -> None:
        """Puts a structure in the middle of the south side of a place, and a path before its door."""
        b, (w, _, d) = self.b, s.size
        ox, oy, oz = x0 + (x1 - x0 + 1 - w) // 2, y - s.ground, z1 - d + 1
        soil = {b.style.ground, s.style.ground}
        for (x, yy, z), state in s.cells.items():
            p = (ox + x, oy + yy, oz + z)
            if state == AIR and p[1] <= y and p in b.cells and yy == s.ground:
                continue
            b.cells[p] = state
            b.data.pop(p, None)
        for (x, yy, z), tags in s.data.items():
            b.data[ox + x, oy + yy, oz + z] = tags
        for (x, yy, z), turn, tags in s.entities:
            b.entities.append(((ox + x, oy + yy, oz + z), turn, tags))
        if s.entry and self.plan.way != "sea":
            ex = ox + s.entry[0]
            for z in range(oz + s.entry[1], z1 + 4):
                for x in (ex, ex + 1):
                    if b.get(x, y, z).name in soil and b.get(x, y + 1, z).name in B.PLANTS | {"air"}:
                        b.set(x, y, z, b.style.path), b.set(x, y + 1, z, "air")

    def fill_lot(self, i: int, j: int, w: int, h: int = 31, y: int = 0) -> None:
        """One building of any size, or four small ones."""
        x0, z0 = self.m + i * LOT, self.m + j * LOT
        e = (LOT - w) // 2
        area = (x0 + e, z0 + e, x0 + LOT - 1 - e, z0 + LOT - 1 - e)
        middle = i == j == self.n // 2
        if middle and self.plan.heart:
            for key in self.rng.sample(self.plan.heart, len(self.plan.heart)):
                if key in self.keys or self.home in KINDS[key].biomes:
                    if (s := self.make(key, ("large", "medium", "small"), w, w, h)) is not None:
                        return self.put(s, *area, y)
        if not middle and self.rng.random() < .55 and self.plan.way != "sea":
            half = w // 2
            small = [self.next(("medium", "small"), half, half, h, 5) for _ in range(4)]
            if sum(s is not None for s in small) > 2:
                for q, s in enumerate(small):
                    x, z = area[0] + q % 2 * half, area[1] + q // 2 * half
                    if s:
                        self.put(s, x, z, x + half - 1, z + half - 1, y)
                return None
        s = self.next(("large", "medium", "small") if self.rng.random() < .6 else ("medium", "small"), w, w, h)
        return self.put(s, *area, y) if s else None

    # -- the ground --------------------------------------------------------------
    def paving(self):
        b, st = self.b, self.b.style
        if self.plan.street == "asphalt":
            return b.rng.choice(("gray_concrete", "black_concrete", "cyan_terracotta"))
        if self.plan.street == "stone":
            return "smooth_stone"
        if self.look:
            return b.aged(self.look.base)
        if st.family in ("desert", "badlands"):
            return [("mud_bricks", 3), ("packed_mud", 2)]
        return [(st.path, 6), ("gravel" if st.path != "gravel" else "coarse_dirt", 1), ("cobblestone", 1)] if self.key == "market_town" else b.aged(st.base)

    def land(self) -> None:
        b, st, n, m, whole = self.b, self.b.style, self.n, self.m, self.whole
        pave, f, asphalt = self.paving(), waves(b, 9), self.plan.street == "asphalt"
        low = [p for p in st.plants if p != "cactus"]
        for x in range(whole):
            for z in range(whole):
                lx, lz = (x - m) % LOT, (z - m) % LOT
                inside = m <= x < whole - m and m <= z < whole - m
                road = inside and (min(lx, LOT - 1 - lx) < 3 or min(lz, LOT - 1 - lz) < 3)
                b.set(x, -1, z, st.under if st.under not in B.FALLING else "stone")
                if road:
                    edge = min(min(lx, LOT - 1 - lx), min(lz, LOT - 1 - lz)) if not (min(lx, LOT - 1 - lx) < 3 and min(lz, LOT - 1 - lz) < 3) else 0
                    if asphalt:
                        dash = edge == 0 and (lx + lz) % 6 < 3 and not (min(lx, LOT - 1 - lx) < 3 and min(lz, LOT - 1 - lz) < 3) and (lx == 0 or lz == 0)
                        b.set(x, 0, z, "smooth_stone" if edge == 2 else "white_concrete" if dash else pave)
                    else:
                        b.set(x, 0, z, b.mix(pave))
                else:
                    b.set(x, 0, z, st.ground)
                    if low and inside and f(x, z) > .45 and b.chance(.3):
                        plant(b, x, 1, z, b.rng.choice(low))
        for i in range(n):
            for j in range(n):
                self.fill_lot(i, j, 26 if i != j or i != n // 2 or n % 2 == 0 else 30)
        for i in range(n):
            for j in range(n):
                self.trim_lot(i, j)
        if self.plan.wall:
            self.walls()
        self.clear()

    def trim_lot(self, i: int, j: int, y: int = 0) -> None:
        """Lamps along the street and trees where nothing stands."""
        b = self.b
        x0, z0 = self.m + i * LOT, self.m + j * LOT
        free = lambda x, z, r, h: all(b.get(x + dx, yy, z + dz).name in B.PLANTS | {"air"} for dx in range(-r, r + 1) for dz in range(-r, r + 1) for yy in range(1, h)) and \
            all(b.get(x + dx, 0, z + dz).name == b.style.ground for dx in range(-r, r + 1) for dz in range(-r, r + 1))  # noqa: E731
        for x, z in ((3, 3), (28, 3), (3, 28), (28, 28), (16, 3), (3, 16), (28, 16), (16, 28)):
            if free(x0 + x, z0 + z, 0, 6):
                b.set(x0 + x, 1, z0 + z, "air"), lamp_post(b, x0 + x, z0 + z, 4)
        for _ in range(6 if b.style.family in ("desert", "badlands") else 60):
            x, z = x0 + b.rng.randint(5, 26), z0 + b.rng.randint(5, 26)
            if free(x, z, 2, 8) and b.style.family not in ("end", "deep_dark"):
                b.set(x, 1, z, "air"), tree(b, x, z, 1, b.rng.randint(4, 6))

    def clear(self) -> None:
        """Whatever the world has above the streets goes away."""
        b, top = self.b, {}
        for (x, y, z), s in b.cells.items():
            if s != AIR:
                lot = (x // 8, z // 8)
                top[lot] = max(y, top.get(lot, 0))
        for x in range(self.whole):
            for z in range(self.whole):
                for y in range(1, min(28, max(9, top.get((x // 8, z // 8), 0) + 2))):
                    if (x, y, z) not in b.cells:
                        b.cells[x, y, z] = AIR

    def walls(self) -> None:
        """A wall around everything, with towers, three open gates and one that a lever moves."""
        b, st, n = self.b, self.b.style, self.whole
        look = self.look
        stuff = look.wall if look and look.wall else b.aged(st.stone)
        whole = B.full(look.base if look else st.stone)
        h, c, k = 6, 4, self.cross
        for t in range(n):
            for d in (-1, 0, 1):
                for x, z in ((t, c + d), (t, n - 1 - c + d), (c + d, t), (n - 1 - c + d, t)):
                    if c - 1 <= min(x, z) and max(x, z) <= n - c:
                        b.fill(x, 0, z, x, h, z, stuff), b.set(x, h, z, whole)
            if c - 1 <= t <= n - c and t % 2 == 0:
                for x, z in ((t, c - 1), (t, n - c), (c - 1, t), (n - c, t)):
                    b.set(x, h + 1, z, whole)
        for x, z, along in ((k, c, "x"), (c, k, "z"), (n - 1 - c, k, "z")):
            for d in range(-2, 2):
                for e in (-1, 0, 1):
                    p = (x + d, z + e) if along == "x" else (x + e, z + d)
                    b.fill(p[0], 1, p[1], p[0], 4 if d in (-1, 0) else 3, p[1], "air"), b.set(p[0], 0, p[1], whole)
        z = n - 1 - c
        sliding_gate(b, k - 1, z, stuff, B.full(look.trim) if look else B.full(st.accent))
        b.fill(k - 5, h, z - 1, k + 4, h, z + 1, whole), b.fill(k - 5, 5, z - 1, k + 4, 5, z + 1, stuff)
        for x in (k - 1, k):
            b.fill(x, 0, z - 2, x, 0, z + 4, whole)
        for x, z, dx, dz in ((k, c, 1, 0), (k, n - 1 - c, 1, 0), (c, k, 0, 1), (n - 1 - c, k, 0, 1)):      # flags over the gates
            for s in (-7, 6):
                b.fill(x + dx * s, h + 1, z + dz * s, x + dx * s, h + 2, z + dz * s, whole), flag(b, x + dx * s, h + 3, z + dz * s, 4)
        for x in (0, n - 8):               # towers in the corners
            for z in (0, n - 8):
                b.fill(x, 0, z, x + 7, 11, z + 7, stuff), b.fill(x + 1, 1, z + 1, x + 6, 5, z + 6, "air"), b.fill(x + 1, 7, z + 1, x + 6, 10, z + 6, "air"), b.fill(x + 1, 6, z + 1, x + 6, 6, z + 6, B.full(st.floor))
                sx, sz = (x + 7 if x == 0 else x), (z + 7 if z == 0 else z)
                b.fill(sx, 1, sz - (2 if z == 0 else -2), sx, 2, sz - (2 if z == 0 else -2), "air")
                for xx in (c, n - 1 - c):  # doors to the walk on the wall
                    if x <= xx <= x + 7:
                        b.fill(xx, 7, sz, xx, 8, sz, "air")
                for zz in (c, n - 1 - c):
                    if z <= zz <= z + 7:
                        b.fill(sx, 7, zz, sx, 8, zz, "air")
                for y in range(1, 7):
                    b.set(x + 2, y, z + 1, "ladder[facing=south]")
                for q in (2, 5):
                    b.fill(x + q, 8, z, x + q, 9, z, st.glass), b.fill(x + q, 8, z + 7, x + q, 9, z + 7, st.glass)
                b.chest(x + 5, 1, z + 5, "north", "village/village_weaponsmith"), b.lamp(x + 4, 5, z + 4, hanging=True), b.lamp(x + 4, 10, z + 4, hanging=True)
                if look:
                    roof(b, look, x, z, x + 7, z + 7, 12)
                else:
                    b.fill(x, 11, z, x + 7, 11, z + 7, whole)
                    for q in range(0, 8, 2):
                        for p in ((x + q, z), (x + 7 - q, z + 7), (x, z + 7 - q), (x + 7, z + q)):
                            b.set(p[0], 12, p[1], whole)
                    flag(b, x + 4, 12, z + 4, 6)

    def fleet(self) -> None:
        self.cross = self.whole // 2
        gather(self)

    # -- in the air ----------------------------------------------------------------
    def sky(self) -> None:
        b, st, n = self.b, self.b.style, self.n
        stone = [("calcite", 2), ("diorite", 2), ("white_concrete", 1)] if self.key == "sky_city" else [("stone", 4), ("andesite", 1), ("mossy_cobblestone", 1)]
        if st.family == "end":
            stone = "end_stone"
        under = st.under if st.under not in B.FALLING else "dirt"
        top = st.ground if st.ground not in B.FALLING else "grass_block"
        b.style = st = _with(st, ground=top, under=under)
        f, g = waves(b, 7), waves(b, 4)
        for i in range(n):
            for j in range(n):
                x0, z0 = i * LOT, j * LOT
                for x in range(LOT):
                    for z in range(LOT):
                        u, v = (x - 15.5) / 15.5, (z - 15.5) / 15.5
                        far = (abs(u) ** 3 + abs(v) ** 3) ** (1 / 3) + .16 * (f(x0 + x, z0 + z) - .5)
                        if far > .96:
                            continue
                        deep = round(9 * (1 - far) ** .7 * (.6 + .8 * g(x0 + x, z0 + z)))
                        for y in range(-deep, 1):
                            b.set(x0 + x, y, z0 + z, top if y == 0 else under if y > -3 else b.mix(stone))
                        if st.plants and b.chance(.14):
                            plant(b, x0 + x, 1, z0 + z, b.rng.choice(st.plants))
                self.fill_lot(i, j, 22, 28)
                self.trim_lot(i, j)
        rail, deck = b.fence(), B.full(st.floor)
        for i in range(n):                 # bridges from island to island
            for j in range(n):
                for along in ("x", "z"):
                    if (i if along == "x" else j) == n - 1:
                        continue
                    q = b.rng.choice((8, 24)) if self.n > 2 else 16
                    a, c = (i + 1) * LOT if along == "x" else (j + 1) * LOT, (j if along == "x" else i) * LOT + q
                    for t in range(a - 7, a + 7):
                        for w in range(-2, 3):
                            x, z = (t, c + w) if along == "x" else (c + w, t)
                            if (x, 0, z) not in b.cells:
                                b.set(x, 0, z, deck if abs(w) < 2 else B.full(st.trim))
                                b.set(x, 1, z, rail if abs(w) == 2 else "air")
        k = self.cross                     # a round place in the middle, with a lift from the ground
        b.disc(k, k, 6, 0, 0, deck, keep=True), b.disc(k, k, 6, -1, -1, B.full(st.trim), inner=-1, keep=True)
        for x in range(k - 7, k + 8):
            for z in range(k - 7, k + 8):
                if 5.4 < math.hypot(x - k, z - k) <= 6.4 and b.empty(x, 1, z) and any((x + dx, 0, z + dz) not in b.cells for dx, _, dz in B.SIDES.values()):
                    b.set(x, 1, z, rail)
        self.lift(k, k)

    def lift(self, x0: int, z0: int) -> None:
        """Two shafts of water: up over soul sand, down over magma."""
        b = self.b
        glass = "white_stained_glass"
        b.fill(x0 - 3, -RISE, z0 - 3, x0 + 3, -RISE, z0 + 3, B.full(b.style.stone))
        for x in range(x0 - 2, x0 + 3):
            for z in range(z0 - 1, z0 + 2):
                shaft = z == z0 and x in (x0 - 1, x0 + 1)
                for y in range(-RISE + 1, 1):
                    b.set(x, y, z, sign("bubble_column", drag=x > x0) if shaft else B.full(b.style.stone) if (y + RISE) % 6 == 0 or x in (x0 - 2, x0 + 2) and z != z0 else glass)
                if shaft:
                    b.set(x, -RISE, z, "magma_block" if x > x0 else "soul_sand")
                    b.set(x, 1, z, "air")
        for x in (x0 - 1, x0 + 1):
            b.door(x, -RISE + 1, z0 + 1, "north", wood="spruce"), b.set(x, -RISE + 3, z0 + 1, B.full(b.style.stone))
            b.set(x, 0, z0 + 1, B.full(b.style.floor)), b.set(x, 0, z0 - 1, B.full(b.style.floor))
        b.set(x0, 1, z0, B.full(b.style.stone)), b.lamp(x0, 2, z0)
        b.lamp(x0 - 3, -RISE + 1, z0 + 3), b.lamp(x0 + 3, -RISE + 1, z0 + 3)

    # -- on and under water ----------------------------------------------------------
    def water(self) -> None:
        b, st, n = self.b, self.b.style, self.n
        stone = b.aged(st.stone if self.key == "canal_city" else st.base)
        quay = B.full(st.stone) if self.key == "canal_city" else B.full(st.floor)
        top = {"beach": "sand"}.get(self.home, st.ground) if self.key == "pirate_haven" else "grass_block"
        b.style = st = _with(st, ground=top, plants=("short_grass", "poppy", "dandelion") if top == "grass_block" else st.plants)
        for i in range(n):
            for j in range(n):
                x0, z0 = i * LOT, j * LOT
                for x in range(3, LOT - 3):
                    for z in range(3, LOT - 3):
                        d = min(x, z, LOT - 1 - x, LOT - 1 - z) - 3
                        b.set(x0 + x, -1, z0 + z, b.mix(stone))
                        b.set(x0 + x, 0, z0 + z, quay if d < 2 else top)
                        if d == 0:
                            b.set(x0 + x, -2, z0 + z, b.mix(stone))
                            if (x - 3) % 6 == 0 and (z - 3) % 6 == 0 or x in (3, 28) and z in (3, 28):
                                b.fill(x0 + x, -8, z0 + z, x0 + x, -3, z0 + z, b.post())
                for x, z in ((3, 3), (28, 3), (3, 28), (28, 28)):
                    b.set(x0 + x, 1, z0 + z, b.fence()), b.set(x0 + x, 2, z0 + z, b.fence()), b.lamp(x0 + x, 3, z0 + z)
                self.fill_lot(i, j, 22)
        deck, rail = st.floor, b.fence()
        for i in range(n):
            for j in range(n):
                for along in ("x", "z"):
                    if (i if along == "x" else j) == n - 1:
                        continue
                    a, c = (i + 1 if along == "x" else j + 1) * LOT, (j if along == "x" else i) * LOT + 4
                    up, down = ("east", "west") if along == "x" else ("south", "north")
                    for t in range(-4, 4):
                        for w in range(0, 4):
                            x, z = (a + t, c + w) if along == "x" else (c + w, a + t)
                            for y in range(1, 6):
                                b.set(x, y, z, "air")
                            side = w in (0, 3)
                            if t in (-4, 3):
                                b.set(x, 1, z, b.stair(deck, up if t < 0 else down)) if not side else b.set(x, 1, z, rail)
                            elif t in (-3, 2):
                                b.set(x, 1, z, B.full(deck)), b.set(x, 2, z, b.stair(deck, up if t < 0 else down)) if not side else b.set(x, 2, z, rail)
                            else:
                                b.set(x, 2, z, b.slab(deck, "top")) if not side else (b.set(x, 2, z, B.full(deck)), b.set(x, 3, z, rail))
                for _ in range(2):         # boats on the canals
                    x, z = i * LOT + b.rng.randint(8, 24), (j + 1) * LOT - 1
                    if j < n - 1 and all((x + t, y, z + s) not in b.cells for t in range(-1, 6) for s in (-1, 0, 1, 2) for y in (0, 1, 2)):
                        boat(b, x, 0, z, b.rng.choice(("oak", "spruce", "birch")))
        for x in (self.cross + 1,):        # nothing floats where the start stands
            for z in range(self.cross + 3, self.cross + 15):
                b.set(x, 1, z, "air", keep=True)

    def sea(self) -> None:
        b, n, whole = self.b, self.n, self.whole
        f = waves(b, 8)
        for x in range(whole):
            for z in range(whole):
                lx, lz = x % LOT, z % LOT
                d = min(min(lx, LOT - 1 - lx), min(lz, LOT - 1 - lz))
                b.set(x, -1, z, "stone")
                b.set(x, 0, z, "prismarine_bricks" if d == 0 else "dark_prismarine" if d == 1 else "gravel" if f(x, z) > .6 else "sand")
                if d == 1 and (lx + lz) % 7 == 0:
                    b.set(x, 0, z, "sea_lantern")
                elif d > 2 and b.chance(.12):
                    sea_plant(b, x, 1, z)
        for i in range(n):
            for j in range(n):
                self.fill_lot(i, j, 32)
        for i in range(n):
            for j in range(n):
                for x, z in ((1, 1), (30, 30)):
                    p = (i * LOT + x, j * LOT + z)
                    if b.empty(p[0], 1, p[1]) or b.get(p[0], 1, p[1]).name not in ("sand",) and b.empty(p[0], 5, p[1]):
                        b.fill(p[0], 1, p[1], p[0], 4, p[1], "prismarine_wall[waterlogged=true]"), b.set(p[0], 5, p[1], "sea_lantern")

    # -- labyrinths ----------------------------------------------------------------
    def passages(self, q: int, core: int) -> set:
        """The open cells of a maze of ``q`` by ``q`` rooms three wide; walls are one block thick."""
        rng, open_, seen = self.rng, set(), {(0, 0)}
        mid = range(q // 2 - core // 2, q // 2 - core // 2 + core)
        stack = [(0, 0)]
        room = lambda i, j: {(i * 4 + x, j * 4 + z) for x in (1, 2, 3) for z in (1, 2, 3)}  # noqa: E731
        door = lambda i, j, di, dj: {(i * 4 + 2 + di * 2 + (x if dj else 0), j * 4 + 2 + dj * 2 + (x if di else 0)) for x in (-1, 0, 1)}  # noqa: E731
        while stack:
            i, j = stack[-1]
            open_ |= room(i, j)
            ways = [(di, dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < q and 0 <= j + dj < q and (i + di, j + dj) not in seen]
            if not ways:
                stack.pop()
                continue
            di, dj = rng.choice(ways)
            open_ |= door(i, j, di, dj)
            seen.add((i + di, j + dj)), stack.append((i + di, j + dj))
        for _ in range(q * q // 14):       # a few ways around
            i, j = rng.randrange(1, q - 1), rng.randrange(1, q - 1)
            open_ |= door(i, j, *rng.choice(((1, 0), (0, 1))))
        lo, hi = mid[0] * 4 + 1, mid[-1] * 4 + 3
        open_ |= {(x, z) for x in range(lo, hi + 1) for z in range(lo, hi + 1)}
        self.core = (lo, hi)
        self.ends = [(i, j) for i in range(q) for j in range(q) if not (i in mid and j in mid) and sum(
            next(iter(door(i, j, di, dj))) in open_ for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1]
        return open_

    def maze(self) -> None:
        b, st, whole = self.b, self.b.style, self.whole
        hedge, q = self.key == "hedge_labyrinth", whole // 4 - 1
        n, h = q * 4 + 1, 4 if hedge else 5
        open_ = self.passages(q, 3)
        self.off = o = (whole - n) // 2
        leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves"
        stuff = [(leaf, 9), ("flowering_azalea_leaves", 1)] if hedge else b.aged(st.stone)
        floor = [("gravel", 3), (st.path, 2)] if hedge else b.aged(st.base)
        way = {(q // 2 * 4 + x, n - 1) for x in (1, 2, 3)}     # the way in from the south
        light = 0
        for x in range(whole):
            for z in range(whole):
                b.set(x, 0, z, st.ground), b.set(x, -1, z, st.under if st.under not in B.FALLING else "stone")
        for x in range(n):
            for z in range(n):
                p = (o + x, o + z)
                if (x, z) in open_ or (x, z) in way:
                    b.set(p[0], 0, p[1], b.mix(floor)), b.fill(p[0], 1, p[1], p[0], h + 1, p[1], "air")
                else:
                    b.fill(p[0], 1, p[1], p[0], h, p[1], stuff)
                    if x % 4 == 0 and z % 4 == 0:
                        light += 1
                        if light % 5 == 0:
                            b.set(p[0], h + 1, p[1], b.fence()), b.lamp(p[0], h + 2, p[1])
                        elif not hedge and light % 2:
                            b.set(p[0], h + 1, p[1], B.full(st.stone))
                        if not hedge:
                            b.fill(p[0], 1, p[1], p[0], h, p[1], B.full(st.accent))
        self.treasures(o, 1, hedge)
        x0 = o + q // 2 * 4                # the gate
        for x in (x0, x0 + 4):
            b.fill(x, 1, o + n - 1, x, h + 2, o + n, B.full(st.stone)), b.lamp(x, h + 3, o + n - 1)
        b.fill(x0, h + 1, o + n - 1, x0 + 4, h + 2, o + n - 1, B.full(st.stone)), b.fill(x0 + 1, 4, o + n - 1, x0 + 3, h, o + n - 1, B.full(st.stone))
        flag(b, x0 + 2, h + 3, o + n - 1, 4)
        self.clear()

    def treasures(self, o: int, y: int, calm: bool) -> None:
        """Chests at dead ends, traps on the way, and the heart of the maze."""
        b, rng, (lo, hi) = self.b, self.rng, self.core
        ends = list(self.ends)
        rng.shuffle(ends)
        for t, (i, j) in enumerate(ends):
            x, z = o + i * 4 + 2, o + j * 4 + 2
            if t % 3 == 0:
                b.chest(x, y, z, rng.choice(list(B.SIDES)), "simple_dungeon" if t % 2 else "village/village_temple")
            elif t % 3 == 1 and not calm and t % 6 == 1:
                b.spawner(x, y, z, rng.choice(("zombie", "skeleton", "spider", "husk")) if not b.style.hot else rng.choice(("blaze", "wither_skeleton", "magma_cube")))
                b.set(x + 1, y, z + 1, "cobweb"), b.set(x - 1, y + 1, z - 1, "air")
            elif t % 3 == 1:
                b.set(x, y, z, "decorated_pot" if not calm else "composter[level=8]")
            else:                          # a plate that lets fly an arrow, or flowers in a garden
                if calm:
                    b.set(x, y, z, rng.choice(("azalea", "flowering_azalea")))
                    continue
                for way, (dx, _, dz) in B.SIDES.items():
                    if B.is_full(b.get(x + 2 * dx, y, z + 2 * dz).name):
                        b.set(x + 2 * dx, y, z + 2 * dz, State("dispenser", (("facing", B.OPPOSITE[way]), ("triggered", "false"))))
                        if b.loot:
                            from .works import _byte
                            b.data[x + 2 * dx, y, z + 2 * dz] = {"id": "minecraft:dispenser", "Items": [{"Slot": _byte(0), "id": "minecraft:arrow", "count": 16}]}
                        b.set(x + dx, y, z + dz, "stone_pressure_plate[powered=false]")
                        break
        c = o + (lo + hi) // 2
        stone = B.full(b.style.stone)
        if calm:
            b.fill(c - 2, y - 1, c - 2, c + 2, y - 1, c + 2, stone), b.ring(c - 2, c - 2, c + 2, c + 2, y, y, stone), b.fill(c - 1, y, c - 1, c + 1, y, c + 1, "water")
            b.fill(c, y, c, c, y + 3, c, stone), b.set(c, y + 4, c, "sea_lantern")
            for s in (-4, 4):
                b.set(c + s, y, c, b.stair(b.style.floor, "east" if s > 0 else "west")), b.chest(c + s, y, c + 1, "south", "village/village_temple")
            return
        b.fill(c - 2, y, c - 2, c + 2, y, c + 2, b.slab(b.style.stone)), b.fill(c - 1, y, c - 1, c + 1, y, c + 1, stone)
        b.set(c, y + 1, c, "gold_block"), b.set(c, y + 2, c, "air")
        for s in (-1, 1):
            b.chest(c + s, y + 1, c, "east" if s > 0 else "west", "stronghold_corridor"), b.set(c + s, y + 2, c, "air")
            b.spawner(c + 4 * s, y, c + 4 * s, "zombie" if not b.style.hot else "blaze")
            for q in (-1, 1):
                b.fill(c + 4 * s, y, c - 4 * q * s if q > 0 else c + 4 * s, c + 4 * s, y + 3, c - 4 * q * s if q > 0 else c + 4 * s, B.full(b.style.accent), keep=True)
            b.lamp(c + 4 * s, y + 4, c + 4 * s), b.lamp(c + 4 * s, y + 4, c - 4 * s)

    def tomb(self) -> None:
        """A maze below the ground with coffins and bones; a crypt leads down."""
        b, st, whole = self.b, self.b.style, self.whole
        q = whole // 4 - 1
        n, y0, h = q * 4 + 1, -8, 3
        open_ = self.passages(q, 5)
        o = self.off = (whole - n) // 2
        stuff, floor, whole_ = b.aged(st.stone), b.aged(st.base), B.full(st.stone)
        for x in range(n):
            for z in range(n):
                px, pz, free = o + x, o + z, (x, z) in open_
                b.set(px, y0, pz, b.mix(floor))
                for y in range(y0 + 1, y0 + h + 1):
                    b.set(px, y, pz, "air" if free else b.mix(stuff))
                b.set(px, y0 + h + 1, pz, b.mix(stuff))
                self.hidden.add((px, y0 + h + 1, pz))
                if free and b.chance(.02):
                    b.set(px, y0 + h, pz, "cobweb")
        for i in range(q):
            for j in range(q):
                x, z = o + i * 4 + 2, o + j * 4 + 2
                roll = b.rng.random()
                walls = [(w, d) for w, d in B.SIDES.items() if (i * 4 + 2 + 2 * d[0], j * 4 + 2 + 2 * d[2]) not in open_]
                if not walls or max(abs(i - q // 2), abs(j - q // 2)) < 4:
                    continue
                way, (dx, _, dz) = b.rng.choice(walls)
                if roll < .16:             # a niche with a skull and a candle
                    b.set(x + 2 * dx, y0 + 2, z + 2 * dz, "air"), b.set(x + 2 * dx, y0 + 2, z + 2 * dz, sign("skeleton_skull", rotation=b.rng.randrange(16)))
                elif roll < .3:
                    b.set(x + dx, y0 + 2, z + dz, State("soul_wall_torch", (("facing", B.OPPOSITE[way]),)))
                elif roll < .4:            # a coffin of stone
                    a = (0, 1) if dx else (1, 0)
                    for t in (0, 1):
                        b.set(x + dx + a[0] * t, y0 + 1, z + dz + a[1] * t, whole_), b.set(x + dx + a[0] * t, y0 + 2, z + dz + a[1] * t, b.slab(st.stone))
                elif roll < .5:
                    b.set(x + dx, y0 + 1, z + dz, b.rng.choice(("bone_block[axis=x]", "candle[candles=3,lit=true]", "decorated_pot", "cobweb")))
        self.treasures(o, y0 + 1, False)
        c = o + (self.core[0] + self.core[1]) // 2             # the crypt above and its winding stairs
        b.fill(c - 9, 0, c - 5, c - 3, 0, c + 5, whole_)
        b.ring(c - 9, c - 4, c - 3, c + 4, 1, 5, stuff), b.fill(c - 8, 1, c - 3, c - 4, 5, c + 3, "air")
        for i in range(4):
            b.fill(c - 9 + i, 6 + i, c - 5, c - 3 - i, 6 + i, c + 5, B.full(st.roof))
        for x in range(c - 8, c - 3):
            b.fill(x, 6, c - 4, x, 9 - abs(x - c + 6) - 1, c - 4, stuff), b.fill(x, 6, c + 4, x, 9 - abs(x - c + 6) - 1, c + 4, stuff)
        b.fill(c - 6, 1, c + 4, c - 6, 2, c + 4, "air"), b.door(c - 6, 1, c + 4, "north", wood="dark_oak")
        for t in range(8):                 # stairs down along the west wall
            z = c + 2 - t
            y = -t
            for x in (c - 8, c - 7):
                b.fill(x, y + 1, z, x, min(5, y + 4), z, "air"), b.set(x, y, z, b.stair(st.stone, "south"))
                b.fill(x, y0, z, x, y - 1, z, whole_) if y > y0 + 0 else None
            for x in (c - 9, c - 6):
                for y1 in range(y0 + 1, 0):
                    if (x, y1, z) not in b.cells or y1 > y0 + h:
                        b.set(x, y1, z, b.mix(stuff))
        z = c - 6
        b.fill(c - 8, y0 + 1, z, c - 7, y0 + h, z + 1, "air"), b.fill(c - 9, 0, z - 1, c - 6, 0, c - 6, whole_)
        for x in range(c - 9, c - 5):
            b.fill(x, y0 + h + 1, z - 1, x, -1, z - 1, stuff)
        b.lamp(c - 6, 5, c, hanging=True), b.lamp(c - 2, 1, c + 3), b.set(c - 2, 0, c + 3, whole_)
        for x, z in ((c - 1, c + 6), (c - 11, c + 6), (c - 11, c - 2), (c - 1, c - 2)):       # graves around
            b.fill(x, 0, z, x, 0, z + 2, "podzol"), b.set(x, 1, z, B.wall(st.stone) if st.stone in B.WITH_STAIRS and st.stone not in ("quartz_block",) else whole_)

    # -- the parts -------------------------------------------------------------------
    def cuts(self) -> list[tuple[int, int]]:
        lots = [(self.m + i * LOT, self.m + (i + 1) * LOT - 1) for i in range(self.n)]
        return [(0, self.m - 1), *lots, (self.whole - self.m, self.whole - 1)] if self.m else lots

    def build(self):
        getattr(self, self.plan.way)()
        b = self.b
        for p in [p for p in b.cells if not (0 <= p[0] < self.whole and 0 <= p[2] < self.whole)]:
            b.drop(*p)                     # eaves that hang over the edge
        b.entities = [e for e in b.entities if 0 <= e[0][0] < self.whole and 0 <= e[0][2] < self.whole]
        if b.style.cold and self.plan.way in ("land", "sky", "maze"):
            for (x, y, z), s in list(b.cells.items()):
                if s != AIR and B.is_full(s.name) and b.get(x, y + 1, z) == AIR and all(b.get(x, y + k, z) == AIR for k in (2, 3, 5, 8)) and "ice" not in s.name:
                    b.cells[x, y + 1, z] = State("snow", (("layers", "1"),))
        for p, s in list(b.cells.items()):
            if s.name.endswith("_leaves"):
                b.cells[p] = s.with_(persistent=True)
            elif s.name in ("grass_block", "dirt_path", "farmland") and B.is_full(b.get(p[0], p[1] + 1, p[2]).name):
                b.cells[p] = State("dirt")
        B.join(b.cells)
        while b.settle():
            B.join(b.cells)
        return b


def _with(style, **changes):
    from dataclasses import replace
    return replace(style, **changes)


def raise_city(config, seed: int):
    """The whole city for the preview, and its parts for the files."""
    from .generator import Structure
    city = City(config.kind, config, seed)
    b = city.build()
    k = city.cross
    lane = [(k + 1, 1 + y, z) for y in range(4) for z in range(k + 3, k + 15)]   # here the command blocks stand
    below = city.plan.way == "tomb"
    lift = -RISE if city.plan.way == "sky" else 0
    away = city.plan.way in ("sky", "tomb", "fleet")    # nothing of the city covers them there
    fluid = State("water") if city.plan.way == "sea" else AIR
    for p in lane if not away else ():
        if p not in b.cells:
            b.cells[p] = fluid
    cuts = city.cuts()
    where = lambda v: next((i for i, (a, z) in enumerate(cuts) if a <= v <= z), 0 if v < cuts[0][0] else len(cuts) - 1)  # noqa: E731
    column = {v: where(v) for v in range(city.whole)}
    boxes: dict = {}
    for p, s in b.cells.items():
        boxes.setdefault((column[p[0]], column[p[2]]), {})[p] = s
    parts, last = {}, None
    for (i, j), cells in sorted(boxes.items()):
        ys = [p[1] for p, s in cells.items() if s != AIR] or [0]
        low, high = min(ys), max(ys)
        slices = [(low, high)] if high - low < 32 else [(y, min(y + 31, high)) for y in range(low, high + 1, 32)]
        for q, (y0, y1) in enumerate(slices):
            x0, z0 = cuts[i][0], cuts[j][0]
            y1 = min(y0 + 31, max(p[1] for p in cells)) if q == len(slices) - 1 else y1
            own = {(x - x0, y - y0, z - z0): s for (x, y, z), s in cells.items() if y0 <= y <= y1}
            data = {(p[0] - x0, p[1] - y0, p[2] - z0): b.data[p] for p in cells if p in b.data and y0 <= p[1] <= y1}
            living = [((x - x0, y - y0, z - z0), turn, tags) for (x, y, z), turn, tags in b.entities if column[x] == i and column[z] == j and y0 <= y <= y1]
            size = (cuts[i][1] - x0 + 1, y1 - y0 + 1, cuts[j][1] - z0 + 1)
            name = f"x{i + 1}z{j + 1}" + (f"y{q + 1}" if len(slices) > 1 else "")
            parts[name] = ((x0, y0, z0), Structure(config, seed, own, data, size, -y0, living, b.style))
            if (i, j) == (column[lane[0][0]], column[lane[0][2]]):
                last = last or name
    if not away:                           # the part that covers the command blocks comes last
        parts[last] = parts.pop(last)
    seen = {p: s for p, s in b.cells.items() if s != AIR and p not in city.hidden}
    y0, y1 = min(p[1] for p in seen), max(p[1] for p in seen)
    s = Structure(config, seed, {(x, y - y0, z): v for (x, y, z), v in seen.items()}, {}, (city.whole, y1 - y0 + 1, city.whole), -y0,
                  [((x, y - y0, z), turn, tags) for (x, y, z), turn, tags in b.entities], b.style)
    s.parts = parts
    s.start = (lane[0][0], 1 + lift, lane[0][2])
    s.sweep = away
    assert not below or lift == 0
    return s


def start_file(s, name: str):
    """The structure whose command blocks put the parts of a city in their places."""
    from .generator import Structure
    x0, y0, z0 = s.start
    orders = [f"place template minecraft:{name}/{part} ~{{}} ~{{}} ~{{}}" for part in s.parts]
    spots, path = [at for at, _ in s.parts.values()], []
    deep, count = 12, len(orders) + s.sweep
    for y in range(4):                     # back and forth, one level above another
        row = range(deep) if y % 2 == 0 else range(deep - 1, -1, -1)
        path += [(1, y, z) for z in row]
    path = path[:count]
    assert len(path) == count, "too many parts"
    cells = {(x, y, z): AIR for x in range(2) for y in range(4) for z in range(deep)}
    data = {}
    for i, p in enumerate(path):
        ahead = path[i + 1] if i + 1 < count else (p[0], p[1] + 1, p[2]) if i == 0 else tuple(2 * a - c for a, c in zip(p, path[i - 1]))
        step = tuple(a - c for a, c in zip(ahead, p))
        facing = next(w for w, d in B.FACES.items() if d == step)
        cells[p] = State("chain_command_block" if i else "command_block", (("conditional", "false"), ("facing", facing)))
        me = (x0 - 1 + p[0], y0 + p[1], z0 + p[2])             # the block stands here in the city
        if i < len(orders):
            order = orders[i].format(*(a - c or "" for a, c in zip(spots[i], me)))
        else:
            order = f"fill ~-1 ~{-p[1] or ''} ~{-p[2] or ''} ~ ~{3 - p[1] or ''} ~{deep - 1 - p[2] or ''} air"
        data[p] = {"id": "minecraft:command_block", "Command": order, "auto": _byte(1 if i else 0), "TrackOutput": _byte(0), "powered": _byte(0), "conditionMet": _byte(1), "UpdateLastExecution": _byte(0)}
    cells[0, 0, 0] = State("redstone_block")
    return Structure(s.config, s.seed, cells, data, (2, 4, deep), -1, [], s.style)


def _byte(n: int):
    from .nbt import Byte
    return Byte(n)


for _key in PLANS:
    kind(_key, suits(_key), {"water": "surface", "sea": "seabed"}.get(PLANS[_key].way, "ground"))(lambda b: None)
