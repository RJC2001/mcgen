"""Homes for animals, with the animals in them."""

from __future__ import annotations

import math
from dataclasses import dataclass

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import furnish, gable, house, surroundings, tree
from .shapes import blob, liquid, pool, rock, round_cells, sign, waves


@dataclass(frozen=True)
class Animal:
    home: str
    many: tuple = (3, 5, 8)
    biomes: tuple = ("plains",)
    tags: tuple = ()                   # names of tags that differ from one to the next, and how many kinds there are


_FARM = ("plains", "forest", "birch_forest", "dark_forest", "cherry", "savanna", "taiga", "jungle", "swamp", "mountains")
_SEA = ("ocean", "beach")
ANIMALS = {
    "cow": Animal("pen", (2, 4, 6), _FARM), "sheep": Animal("pen", (3, 5, 8), _FARM, (("Color", 16),)), "pig": Animal("pen", (2, 4, 7), _FARM),
    "chicken": Animal("coop", (3, 6, 9), _FARM), "rabbit": Animal("hutch", (3, 5, 8), ("snowy", "desert", "plains", "cherry"), (("RabbitType", 6),)),
    "goat": Animal("crag", (2, 3, 5), ("mountains", "snowy")), "horse": Animal("stalls", (2, 3, 4), ("plains", "savanna"), (("Variant", 7),)),
    "donkey": Animal("stalls", (2, 3, 4), ("plains", "savanna")), "mule": Animal("stalls", (2, 3, 4), ("plains", "savanna", "mountains")),
    "llama": Animal("pen", (2, 4, 6), ("savanna", "mountains"), (("Variant", 4),)), "camel": Animal("camp", (1, 2, 3), ("desert", "badlands")),
    "mooshroom": Animal("pen", (2, 4, 6), ("mushroom",)), "cat": Animal("cottage", (3, 5, 7), ("plains", "forest", "birch_forest", "cherry", "swamp", "taiga", "savanna", "desert", "snowy")),
    "wolf": Animal("woods", (2, 3, 5), ("taiga", "forest", "snowy", "savanna", "jungle")), "fox": Animal("woods", (2, 3, 5), ("taiga", "snowy")),
    "panda": Animal("woods", (1, 2, 4), ("jungle",)), "polar_bear": Animal("ice", (1, 2, 3), ("snowy", "ocean")),
    "armadillo": Animal("woods", (2, 3, 5), ("savanna", "badlands")), "sniffer": Animal("woods", (1, 1, 2), ("cherry", "plains", "forest")),
    "parrot": Animal("aviary", (3, 5, 8), ("jungle",), (("Variant", 5),)), "bee": Animal("meadow", (3, 5, 9), ("plains", "birch_forest", "cherry", "forest", "lush_caves")),
    "frog": Animal("pond", (2, 4, 6), ("swamp", "mangrove")), "turtle": Animal("pond", (2, 3, 5), ("beach",)),
    "axolotl": Animal("tank", (2, 4, 7), ("lush_caves",), (("Variant", 4),)), "squid": Animal("tank", (1, 3, 5), _SEA),
    "dolphin": Animal("tank", (1, 2, 3), _SEA), "strider": Animal("fire", (2, 3, 5), ("nether_wastes", "crimson_forest", "basalt")),
    "ocelot": Animal("woods", (2, 3, 5), ("jungle",)), "villager": Animal("cottage", (1, 2, 4), ("plains", "savanna", "taiga", "snowy", "desert", "jungle", "swamp")),
    "wandering_trader": Animal("camp", (1, 1, 1), ("plains", "savanna", "desert", "badlands", "forest", "taiga", "birch_forest")),
    "trader_llama": Animal("camp", (2, 3, 5), ("plains", "savanna", "desert", "badlands", "forest", "taiga", "birch_forest"), (("Variant", 4),)),
    "iron_golem": Animal("plaza", (1, 1, 2), ("plains", "savanna", "taiga", "snowy", "desert", "forest", "cherry")),
    "copper_golem": Animal("plaza", (2, 3, 5), ("plains", "savanna", "badlands", "forest", "dripstone", "mountains")),
    "snow_golem": Animal("snowfield", (2, 3, 5), ("snowy", "mountains", "taiga")), "bat": Animal("grotto", (3, 5, 8), ("dripstone", "lush_caves", "mountains", "deep_dark", "pale_garden")),
    "allay": Animal("aviary", (2, 4, 6), ("dark_forest", "plains", "cherry", "forest", "pale_garden")), "happy_ghast": Animal("dock", (1, 1, 2), ("plains", "savanna", "cherry", "mountains", "snowy", "beach")),
    "cod": Animal("tank", (4, 8, 14), _SEA), "salmon": Animal("tank", (3, 6, 10), (*_SEA, "taiga", "snowy")), "tropical_fish": Animal("tank", (5, 10, 16), (*_SEA, "jungle", "lush_caves", "mangrove")),
    "pufferfish": Animal("tank", (2, 4, 7), _SEA), "tadpole": Animal("tank", (4, 7, 12), ("swamp", "mangrove")), "glow_squid": Animal("tank", (1, 3, 5), ("deep_dark", "dripstone", "lush_caves", *_SEA)),
    "nautilus": Animal("tank", (1, 2, 4), _SEA),
}
_ADULT = {"squid", "dolphin", "parrot", "camel", "sniffer", "wandering_trader", "trader_llama", "iron_golem", "copper_golem", "snow_golem", "bat", "allay", "happy_ghast",
          "cod", "salmon", "tropical_fish", "pufferfish", "tadpole", "glow_squid", "nautilus", "frog"}
_SMALL = {"rabbit", "chicken", "frog", "cat", "parrot", "bee", "fox", "axolotl", "cod", "salmon", "tropical_fish", "pufferfish", "tadpole", "bat", "allay", "villager", "copper_golem"}


def _tags(b: Build) -> dict:
    """What tells one animal from another of its kind."""
    rng, tags = b.rng, {name: b.rng.randrange(n) for name, n in ANIMALS[b.mob].tags}
    if b.mob == "tropical_fish":
        tags["Variant"] = rng.randrange(2) | rng.randrange(6) << 8 | rng.randrange(16) << 16 | rng.randrange(8) << 24
    elif b.mob == "trader_llama":
        tags["Tame"] = True                # or it would leave after a while
    elif b.mob == "villager":
        home = {"savanna": "savanna", "taiga": "taiga", "snowy": "snow", "desert": "desert", "jungle": "jungle", "swamp": "swamp"}.get(b.style.family, "plains")
        work = rng.choice(("farmer", "librarian", "cleric", "armorer", "butcher", "cartographer", "fletcher", "mason", "shepherd", "toolsmith"))
        tags["VillagerData"] = {"type": "minecraft:" + home, "profession": "minecraft:" + work, "level": rng.randint(1, 5)}
    return tags


@kind("habitat")
def habitat(b: Build) -> None:
    animal = ANIMALS[b.mob]
    HOMES[animal.home](b, b.pick(*animal.many))


def put(b: Build, many: int, spots, y=None, swim: bool = False) -> None:
    """Sets the animals on free places, not two on one."""
    spots = sorted(set(spots))
    b.rng.shuffle(spots)
    done: list = []
    room = 1.5 if b.mob in _SMALL else 3 if b.mob in ("camel", "sniffer", "dolphin", "polar_bear", "horse") else 2.2
    for spot in spots:
        x, z = spot[0], spot[-1]
        yy = spot[1] if len(spot) == 3 else y if y is not None else 1
        if len(done) == many:
            return
        if any(math.hypot(x - a, z - c) < room and abs(yy - e) < 3 for a, e, c in done):
            continue
        if not swim and not all(b.empty(x + dx, yy + dy, z + dz) or b.get(x + dx, yy + dy, z + dz).name in B.PLANTS
                                for dx in (0, 1) for dz in (0, 1) for dy in (0, 1)):
            continue
        tags = _tags(b)
        if b.mob not in _ADULT and done and b.chance(.25):
            tags["Age"] = -24000           # a young one
        b.entity(x, yy, z, b.mob, turn=b.rng.randrange(8) * 45, **tags)
        done.append((x, yy, z))


def enclosure(b: Build, w, d, soil=None, what: str = "") -> list:
    """Ground with a fence and a gate; tells the places inside."""
    st = b.style
    b.fill(0, 0, 0, w, 0, d, soil or [(st.ground, 5), ("coarse_dirt" if st.ground == "grass_block" else st.ground, 1)])
    b.ring(0, 0, w, d, 1, 1, what or b.fence())
    m = w // 2
    b.set(m, 1, d, State(st.floor + "_fence_gate", (("facing", "south"),)))
    for x in (0, w):
        for z in (0, d):
            b.set(x, 1, z, b.post()), b.lamp(x, 2, z)
    b.entry = (m, d + 1)
    return [(x, z) for x in range(1, w - 1) for z in range(1, d - 1)]


def trough(b: Build, x, z, long: int = 3) -> None:
    for i in range(long):
        b.set(x + i, 1, z, "water_cauldron[level=3]" if not b.style.hot else "cauldron")


def pen(b: Build, many: int) -> None:
    st = b.style
    w, d = b.pick((11, 10), (15, 13), (21, 17))
    spots = enclosure(b, w, d)
    k = b.pick(4, 6, 8)                    # a shelter at the back
    b.fill(1, 0, 1, k, 0, 3, "coarse_dirt")
    for x in range(1, k + 1):
        b.fill(x, 1, 1, x, 3, 1, B.full(st.floor))
    for x in (1, k):
        b.fill(x, 1, 1, x, 3, 1, b.post()), b.fill(x, 1, 4, x, 2, 4, b.post())
    for z in range(0, 6):
        for x in range(0, k + 2):
            b.set(x, 4 if z < 4 else 3, z, b.slab(st.roof, "bottom" if z in (2, 3) else "top"))
    b.fill(1, 1, 2, 1, 1, 3, "hay_block"), b.set(k, 1, 2, "hay_block[axis=x]"), b.set(1, 2, 2, "hay_block")
    trough(b, w - 4, 1)
    if b.mob == "mooshroom":
        for _ in range(6):
            x, z = b.rng.choice(spots)
            if b.empty(x, 1, z) and b.get(x, 0, z).name == "mycelium":
                b.set(x, 1, z, b.rng.choice(("red_mushroom", "brown_mushroom")))
    elif b.mob == "pig":
        for x, z in round_cells(1.6, .3, b, w - 4, d - 4):
            b.set(x, 0, z, "mud")
    put(b, many, spots)
    surroundings(b, 2, trees=1)


def coop(b: Build, many: int) -> None:
    st = b.style
    w, d = b.pick((9, 9), (12, 11), (17, 14))
    spots = enclosure(b, w, d)
    x1, z1, y = b.pick(4, 5, 6), 4, 2      # a small house on legs
    for x in (1, x1):
        for z in (1, z1):
            b.fill(x, 1, z, x, 5, z, b.post())
    b.fill(1, y, 1, x1, y, z1, B.full(st.floor)), b.fill(1, y + 1, 1, x1, y + 2, z1, "air")
    b.ring(1, 1, x1, z1, y + 1, y + 2, st.wall, keep=True)
    b.fill(2, y + 1, z1, 2, y + 1, z1, "air"), b.set(x1, y + 2, 2, st.glass)
    for x in range(2, x1):
        b.set(x, y + 1, 2, "hay_block")
    gable(b, 1, 1, x1, z1, y + 3, st.roof, st.trim, st.wall, along="x")
    b.set(2, 2, z1 + 1, b.stair(st.floor, "north")), b.set(2, 1, z1 + 1, B.full(st.floor)), b.set(2, 1, z1 + 2, b.stair(st.floor, "north"))
    b.set(w - 2, 1, 1, "composter[level=5]"), b.chest(w - 1, 1, 1, "south", "village/village_plains_house")
    for _ in range(5):
        x, z = b.rng.choice(spots)
        if b.empty(x, 1, z) and z > 5:
            b.set(x, 0, z, "farmland[moisture=0]"), b.set(x, 1, z, "wheat[age=2]")
    put(b, many, [s for s in spots if s[1] > 5 or s[0] > x1 + 1])
    surroundings(b, 2)


def hutch(b: Build, many: int) -> None:
    w, d = b.pick((10, 9), (13, 12), (18, 15))
    spots = enclosure(b, w, d)
    f, top = waves(b, 5), {}
    for x, z in spots:                     # a knoll with burrows
        far = math.hypot((x - w / 2) / (w * .32), (z - d * .42) / (d * .32))
        if far < 1:
            top[x, z] = h = round(3.2 * (1 - far ** 2) * (.7 + .5 * f(x, z)))
            for y in range(1, h + 1):
                b.set(x, y, z, b.style.ground if y == h else b.style.under)
    for x in (w // 2 - 2, w // 2 + 2):
        for z in range(round(d * .42), d - 2):
            if not b.empty(x, 1, z):
                b.set(x, 1, z, "air")
    for x in range(2, w - 2, 2):
        b.set(x, 0, d - 2, "farmland[moisture=7]"), b.set(x, 1, d - 2, "carrots[age=7]")
    b.set(1, 1, d - 1, "water_cauldron[level=2]" if not b.style.hot else "cauldron")
    put(b, many, [(x, top.get((x, z), 0) + 1, z) for x, z in spots])
    surroundings(b, 2)


def crag(b: Build, many: int) -> None:
    from .nature import hill
    r = b.pick(7, 10, 14)
    hill(b)
    stone = rock(b)
    f = waves(b, 4)
    tops = {}
    for (x, y, z), s in list(b.cells.items()):
        if B.is_full(s.name) and not s.name.endswith(("_log", "_leaves")):
            tops[x, z] = max(tops.get((x, z), 0), y)
    for (x, z), y in tops.items():
        if f(x, z) > .5:
            b.set(x, y, z, b.mix(stone))
            if not b.empty(x, y + 1, z) and b.get(x, y + 1, z).name in B.PLANTS:
                b.set(x, y + 1, z, "air")
    put(b, many, [(x, y + 1, z) for (x, z), y in tops.items() if math.hypot(x, z) < r - 2 and
                  all(tops.get((x + dx, z + dz), 0) <= y for dx in (0, 1) for dz in (0, 1))])


def stalls(b: Build, many: int) -> None:
    from .houses import stable
    stable(b)
    n = b.pick(2, 3, 5)
    put(b, many, [(x * 4 + 2, 3) for x in range(n)] + [(x * 4 + 2, 2) for x in range(n)])


def camp(b: Build, many: int) -> None:
    """A caravan at rest by a well."""
    st = b.style
    r = b.pick(7, 9, 13)
    b.fill(-r, 0, -r + 2, r, 0, r - 2, st.ground)
    b.ring(-1, -1, 1, 1, 0, 1, B.full(st.base)), b.set(0, 0, 0, "water"), b.set(0, -1, 0, B.full(st.base)), b.set(0, 1, 0, "air")
    for x in (-1, 1):
        b.fill(x, 2, 0, x, 3, 0, b.fence())
    b.fill(-1, 4, -1, 1, 4, 1, b.slab(st.roof)), b.set(0, 3, 0, "air")
    for i, (cx, cz) in enumerate([(-r + 3, -r + 5), (r - 3, -r + 5), (r - 3, r - 5)][:b.pick(1, 2, 3)]):    # tents
        dye = (st.dye, st.dye2, "yellow")[i] + "_wool"
        for z in range(-2, 3):
            for k in range(3):
                b.set(cx - 2 + k, 1 + k, cz + z, dye), b.set(cx + 2 - k, 1 + k, cz + z, dye)
            for x in (-1, 0, 1):
                b.set(cx + x, 1, cz + z, "air" if x else st.dye + "_carpet")
        b.chest(cx, 1, cz - 2, "south", "village/village_desert_house")
    b.set(3, 0, 3, B.full(st.base)), b.set(3, 1, 3, "campfire[lit=true,signal_fire=false]")
    for x, z in ((-3, 4), (-4, 4)):
        b.set(x, 1, z, "hay_block")
    put(b, many, [(x, z) for x in range(-r + 2, r - 2) for z in range(-1, r - 4) if math.hypot(x, z) > 3 and math.hypot(x - 3, z - 3) > 2])
    if b.mob == "wandering_trader":
        for x, z in ((3, -3), (-3, -3)):
            if b.empty(x, 1, z) and b.empty(x, 2, z):
                b.entity(x, 1, z, "trader_llama", turn=180, Variant=b.rng.randrange(4), Tame=True)
    surroundings(b, 1)


def cottage(b: Build, many: int) -> None:
    w, d = b.pick((7, 7), (9, 8), (12, 9))
    rooms = house(b, 0, 0, w, d, 1, 4, "side")
    room = rooms[0]
    y = room.y
    for i, (x, h) in enumerate(((1, 2), (w - 1, 3), (w - 3, 1)) if b.mob == "cat" else ()):         # posts to scratch and places to sleep
        b.fill(x, y, 2, x, y + h - 1, 2, "stripped_oak_log[axis=y]"), b.set(x, y + h, 2, (b.style.dye, "white", "yellow")[i] + "_wool")
        room.keep(x, 2)
    put(b, many, [(x, y, z) for x in range(1, w - 1) for z in range(3, d - 1)] + [(x, 1, d + 3) for x in range(0, w)])
    furnish(room, ["chest:village/village_fisher", "lamp", "bed", "barrel:village/village_fisher"] if b.mob == "cat" else
            ["bed", "lectern", "chest:village/village_plains_house", "table", "furnace", "composter", "bed", "shelf"])
    surroundings(b, 3, trees=1)


def woods(b: Build, many: int) -> None:
    """A den among trees or whatever the animal likes to eat."""
    st = b.style
    r = b.pick(7, 10, 13)
    from .parts import ground
    ground(b, -r, -r, r, r)
    food = {"panda": "bamboo", "fox": "sweet_berry_bush", "sniffer": "torchflower", "wolf": "", "armadillo": "dead_bush"}.get(b.mob, "")
    q = b.pick(2, 2.6, 3.4)                # the den
    cz = -round(r * .45)
    blob(b, 0, 0, cz, q + 1.4, q + .6, q + 1, [(st.ground, 2), *rock(b)] if st.ground not in B.FALLING else rock(b), keep=False)
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    for x in (-1, 0, 1):
        for z in range(cz - 1, cz + round(q) + 3):
            b.fill(x, 1, z, x, 2, z, "air")
    b.set(0, 1, cz - 1, "hay_block")
    if b.mob == "wolf":
        b.set(1, 1, cz - 1, "bone_block[axis=x]")
    cells = [(x, z) for x in range(-r + 2, r - 1) for z in range(-r + 2, r - 1) if math.hypot(x, z) < r - 1.5]
    if food:
        for x, z in b.rng.sample(cells, b.pick(14, 30, 60)):
            if b.get(x, 0, z).name in B.SOIL | B.SAND and b.empty(x, 1, z) and z > cz + q + 1 and (x * 3 + z) % 4 == 0 or food == "bamboo" and abs(x) > r * .5 \
                    and b.empty(x, 1, z) and (x, 0, z) in b.cells:
                if food == "bamboo":
                    b.set(x, 0, z, "podzol")
                    tall = b.rng.randint(4, 9)
                    for y in range(1, tall + 1):
                        b.set(x, y, z, sign("bamboo", age=1, stage=0, leaves="large" if y >= tall - 1 else "none"))
                else:
                    b.set(x, 1, z, "sweet_berry_bush[age=3]" if food.startswith("sweet") else food)
    for x, z in b.rng.sample(cells, 20)[:b.pick(5, 9, 16)]:
        if abs(x) > 3 and b.empty(x, 1, z) and all(b.empty(x + i, y, z + j) for i in (-2, 0, 2) for j in (-2, 0, 2) for y in (2, 4)) and b.mob != "sniffer":
            tree(b, x, z, 1, 5)
    put(b, many, [c for c in cells if (c[0], 0, c[1]) in b.cells and (c[0] + 1, 0, c[1] + 1) in b.cells and c[1] > cz + q + 1])


def ice(b: Build, many: int) -> None:
    from .nature import iceberg
    r = b.pick(6, 9, 13)
    iceberg(b)
    for x in range(-r - 1, r + 2):         # a flat floe around the berg
        for z in range(-r - 1, r + 2):
            if math.hypot(x, z) <= r and (x, 0, z) in b.cells and z > 0:
                b.fill(x, 1, z, x, 20, z, "air"), b.set(x, 0, z, "snow_block")
    for x, z in round_cells(1, 0, None, -2, round(r * .5)):
        b.set(x, 0, z, "water"), b.set(x, -1, z, "packed_ice")
    put(b, many, [(x, z) for x in range(-r + 2, r - 2) for z in range(1, r - 1) if math.hypot(x + 1, z + 1) < r - 2 and (x, 0, z) in b.cells
                  and b.get(x, 0, z).name == "snow_block" and b.get(x + 1, 0, z + 1).name == "snow_block"])


def aviary(b: Build, many: int) -> None:
    st = b.style
    r, h = b.pick(4, 6, 8), b.pick(5, 6, 8)
    b.disc(0, 0, r + 1, 0, 0, B.full(st.base)), b.disc(0, 0, r - 1, 0, 0, "grass_block")
    b.disc(0, 0, r, 1, h, "iron_bars", inner=r - .9)
    for i in range(8):
        a = i * math.pi / 4 + .39
        b.fill(round(math.cos(a) * r), 1, round(math.sin(a) * r), round(math.cos(a) * r), h, round(math.sin(a) * r), b.post())
    for y in range(0, r + 1):
        w = math.sqrt(max(0, r * r - y * y))
        b.disc(0, 0, w, h + 1 + y, h + 1 + y, B.full(st.trim) if y in (0, r) else "iron_bars", inner=w - 1.2 if y < r - 1 else -1)
    trunk = "amethyst_block" if b.mob == "allay" else "jungle_log"
    b.fill(0, 1, 0, 0, h, 0, trunk)
    perches = []
    for i, (dx, _, dz) in enumerate(B.SIDES.values()):
        y = 2 + i % 3 + (h > 5)
        for t in range(1, r - 1):
            b.set(dx * t, y, dz * t, sign("jungle_log", axis="x" if dx else "z") if trunk == "jungle_log" else trunk)
            if t > 1:
                perches.append((dx * t, y + 1, dz * t))
        b.set(dx * (r - 2), y + 1, dz, "jungle_leaves") if not dx else b.set(dx, y + 1, dz * (r - 2) + 1, "jungle_leaves")
    b.fill(-1, 1, r, 1, 3, r, B.full(st.floor)), b.door(0, 1, r)
    for x, z in round_cells(r - 1.6):
        if b.empty(x, 1, z) and b.chance(.3) and abs(x) + abs(z) > 1:
            b.set(x, 1, z, b.rng.choice(("fern", "short_grass", "poppy")))
    b.rng.shuffle(perches)
    for i, (x, y, z) in enumerate(perches[:many]):
        b.entity(x, y, z, b.mob, turn=b.rng.randrange(8) * 45, **({"Variant": i % 5} if b.mob == "parrot" else {}))
    b.entry = (0, r + 2)
    surroundings(b, 2, trees=1)


def meadow(b: Build, many: int) -> None:
    from .crops import apiary
    apiary(b)
    x0, _, z0, x1, _, z1 = b.bounds()
    put(b, many, [(x, 3 + (x + z) % 3, z) for x in range(x0 + 3, x1 - 3) for z in range(z0 + 3, z1 - 3)])


def pond(b: Build, many: int) -> None:
    from .nature import pond as water_
    r = b.pick(6, 9, 13)
    water_(b)
    shore = [(x, z) for x in range(-r + 1, r) for z in range(-r + 1, r) if (x, 0, z) in b.cells and B.is_full(b.get(x, 0, z).name) and
             math.hypot(x, z) < r * .95 and b.empty(x, 1, z)]
    if b.mob == "turtle":
        for x, z in b.rng.sample(shore, min(len(shore), 3)):
            if b.get(x, 0, z).name == "sand":
                b.set(x, 1, z, sign("turtle_egg", eggs=b.rng.randint(1, 4), hatch=0))
    else:
        for (x, y, z), s in list(b.cells.items()):
            if s.name == "water" and y == 0 and b.empty(x, 1, z) and b.chance(.1):
                b.set(x, 1, z, "frogspawn")
    put(b, many, [s for s in shore if b.empty(s[0], 1, s[1])])


def tank(b: Build, many: int) -> None:
    """An aquarium: glass on all sides and a piece of the sea in it."""
    w, d, h = b.pick((7, 6, 5), (12, 8, 7), (18, 12, 10))
    lush = b.mob in ("axolotl", "tadpole")
    frame = "moss_block" if lush else "deepslate_tiles" if b.mob == "glow_squid" else "prismarine_bricks"
    b.fill(0, 0, 0, w, 1, d, "clay" if lush else "sand")
    b.ring(0, 0, w, d, 0, 1, B.full(frame))
    b.fill(1, 2, 1, w - 1, h, d - 1, "water")
    b.ring(0, 0, w, d, 2, h, "glass")
    for x in (0, w):
        for z in (0, d):
            b.fill(x, 0, z, x, h + 1, z, "oak_log[axis=y]" if lush else "dark_prismarine")
    b.ring(0, 0, w, d, h + 1, h + 1, b.slab("oak" if lush else "dark_prismarine"), keep=True)
    for _ in range(b.pick(6, 16, 36)):
        x, z = b.rng.randint(1, w - 1), b.rng.randint(1, d - 1)
        if b.get(x, 2, z).name != "water":
            continue
        roll = b.rng.random()
        if roll < .5:
            b.set(x, 2, z, "seagrass")
        elif roll < .7:
            tall = b.rng.randint(1, h - 3)
            for y in range(2, 2 + tall):
                b.set(x, y, z, "kelp_plant")
            b.set(x, 2 + tall, z, "kelp[age=25]")
        else:
            c = b.rng.choice(("tube", "brain", "bubble", "fire", "horn"))
            b.set(x, 2, z, c + "_coral_block" if not lush else "moss_block")
            b.set(x, 3, z, sign(c + "_coral", waterlogged=True) if not lush else "sea_pickle[pickles=3,waterlogged=true]")
    for x in range(2, w - 1, 5):
        b.set(x, 1, d // 2, "sea_lantern")
    put(b, many, [(x, y, z) for x in range(2, w - 2) for y in range(3, h - 1) for z in range(2, d - 2)], swim=True)
    m = w // 2                             # stairs to look in from above
    b.fill(m - 1, 1, d + 1, m + 1, 1, d + 1, "oak_stairs[facing=north]") if b.size == "small" else None
    b.entry = (m, d + 2)
    surroundings(b, 2)


def fire(b: Build, many: int) -> None:
    r = b.pick(7, 10, 13)
    st = b.style
    from .parts import ground
    ground(b, -r, -r, r, r)
    cells = round_cells(r * .55, r * .1, b)
    b.disc(0, 0, r * .8, -2, -1, "blackstone")
    pool(b, cells, 0, "lava" if st.hot else liquid(b).replace("water", "lava"), (("magma_block", 2), ("blackstone", 2)))
    for x, z in round_cells(r * .85):
        if (x, z) not in cells and (x, 0, z) in b.cells and b.chance(.2) and b.empty(x, 1, z) and st.hot:
            b.set(x, 0, z, "warped_nylium"), b.set(x, 1, z, "warped_fungus")
    for x in range(-round(r * .85), round(r * .85) + 1):                     # a causeway
        b.set(x, 0, 0, "polished_blackstone_bricks") if (x, 0) in cells else None
    put(b, many, [c for c in cells if abs(c[1]) > 1], swim=True)


def plaza(b: Build, many: int) -> None:
    """A square with a bell for golems of iron, a store with chests for those of copper."""
    st, copper = b.style, b.mob == "copper_golem"
    r = b.pick(6, 8, 11)
    b.disc(0, 0, r, 0, 0, [("waxed_cut_copper", 3), ("waxed_exposed_cut_copper", 1)] if copper else [(B.full(st.base), 2), (B.full(st.stone), 2)])
    post = "waxed_copper_block" if copper else b.post()
    k = 2 if b.size == "small" else 3
    for x in (-k, k):
        for z in (-k, k):
            b.fill(x, 1, z, x, 4, z, post)
    for i in range(k + 1):
        b.fill(-k - 1 + i, 5 + i, -k - 1 + i, k + 1 - i, 5 + i, k + 1 - i, "waxed_oxidized_cut_copper" if copper else B.full(st.roof))
    if copper:
        for x in range(-k + 1, k):
            b.chest(x, 1, -k, "south", "village/village_toolsmith") if x % 2 == 0 else b.barrel(x, 1, -k, "up", "village/village_toolsmith")
        b.lamp(0, 4, 0, hanging=True)
    else:
        b.set(0, 1, 0, B.full(st.stone)), b.set(0, 2, 0, "bell[attachment=floor,facing=south]")
    for i in range(b.pick(4, 6, 8)):
        a = 2 * math.pi * (i + .5) / b.pick(4, 6, 8)
        x, z = round(math.cos(a) * (r - 1)), round(math.sin(a) * (r - 1))
        b.set(x, 1, z, b.fence(st.floor if not copper else st.base)), b.lamp(x, 2, z)
    put(b, many, [(x, z) for x, z in round_cells(r - 2) if max(abs(x), abs(z)) > k + 1 or z > k])
    surroundings(b, 3, trees=2, lamps=0)


def snowfield(b: Build, many: int) -> None:
    """Two forts of snow and heaps of ammunition."""
    from .parts import ground
    r = b.pick(7, 10, 13)
    ground(b, -r, -r, r, r)
    for x, z in round_cells(r * .85):
        if (x, 0, z) in b.cells:
            b.set(x, 0, z, "snow_block"), b.set(x, 1, z, "air")
    k = b.pick(2, 3, 4)
    for s in (-1, 1):
        z = s * round(r * .55)
        for x in range(-k, k + 1):
            b.fill(x, 1, z, x, 2 if x % 2 else 3, z, "snow_block")
            if abs(x) == k:
                b.fill(x, 1, z, x, 2, z + s * 2, "packed_ice")
        b.set(0, 1, z + s, "packed_ice"), b.set(0, 2, z + s, "jack_o_lantern[facing=%s]" % ("south" if s > 0 else "north"))       # on snow it would come alive
    b.set(-k - 1, 1, 0, "snow_block"), b.set(-k, 1, 0, "snow[layers=4]"), b.set(-k - 1, 2, 0, "snow[layers=5]")
    for x, z in ((-r + 3, r // 3), (r - 3, -r // 3)):
        if b.size != "small":
            tree(b, x, z, 1, 5)
    put(b, many, [(x, z) for x, z in round_cells(r * .8) if abs(z) < r * .5 - 1 and x > -k + 1])


def grotto(b: Build, many: int) -> None:
    """A cave in a boulder, with room under its roof."""
    from .parts import ground
    r = b.pick(6, 8, 11)
    ground(b, -r - 2, -r - 2, r + 2, r + 2)
    high = round(r * .9)
    blob(b, 0, 0, 0, r, high, r, rock(b), keep=False)
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    inside = [(x, y, z) for x in range(-r, r + 1) for y in range(1, high) for z in range(-r, r + 1)
              if (x / (r - 1.8)) ** 2 + (y / (high - 1.6)) ** 2 + (z / (r - 1.8)) ** 2 < 1]
    for p in inside:
        b.set(*p, "air")
    for z in range(0, r + 2):
        b.fill(-1, 1, z, 1, 3, z, "air")
    free_ = []
    for x, y, z in inside:
        if y > 2 and (x, y + 1, z) not in inside:
            if b.chance(.2) and abs(x) > 1:
                b.set(x, y, z, "pointed_dripstone[thickness=tip,vertical_direction=down]")
            else:
                free_.append((x, y - 1, z))
        elif y == 1 and abs(x) > 1 and b.chance(.07):
            b.set(x, y, z, "pointed_dripstone[thickness=tip,vertical_direction=up]")
    b.set(0, 0, 0, "glowstone")
    for x, z in round_cells(r - 2):
        if b.chance(.2) and (x or z):
            b.set(x, 0, z, b.rng.choice(("gravel", "clay")))
    put(b, many, free_)


def dock(b: Build, many: int) -> None:
    """A landing with steps, high enough to climb on a ghast."""
    st = b.style
    r = b.pick(6, 8, 11)
    b.disc(0, 0, r, 0, 0, st.ground)
    x0, h = -r + 1, 4
    for x in (x0, x0 + 3):
        for z in (-2, 2):
            b.fill(x, 1, z, x, h, z, b.post())
    b.fill(x0, h, -2, x0 + 3, h, 2, B.full(st.floor))
    for z in (-2, 2):
        b.fill(x0, h + 1, z, x0 + 3, h + 1, z, b.fence()), b.lamp(x0, h + 2, z)
    b.fill(x0, h + 1, -1, x0, h + 1, 1, b.fence())
    b.set(x0, h + 1, 0, "air")
    for y in range(1, h + 1):
        b.set(x0 - 1, y, 0, "ladder[facing=west]")
    for y in range(1, h):
        b.set(x0, y, 0, B.full(st.floor))
    b.fill(x0 + 1, 1, 0, x0 + 1, 1, 1, "hay_block"), b.set(x0 + 2, 1, 1, "water_cauldron[level=3]")
    for i in range(b.pick(1, 1, 2)):       # what it eats
        b.fill(r - 3, 1, -1 + 3 * i, r - 3, 1 + i % 2, 0 + 3 * i, "snow_block")
    for i in range(many):
        b.entity(x0 + 7 if many == 1 else x0 + 7 + i * 6, h - 1, -3 + 6 * i if many > 1 else 0, b.mob, turn=90)
    surroundings(b, 2, lamps=0)


HOMES = {f.__name__: f for f in (plaza, snowfield, grotto, dock, pen, coop, hutch, crag, stalls, camp, cottage, woods, ice, aviary, meadow, pond, tank, fire)}
