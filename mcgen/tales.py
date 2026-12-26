"""Tales told at bedtime: the sweet ones and the ones with teeth."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, battlement, cone, free, furnish, gable, hip, house, surroundings
from .shapes import blob, dress, line, rock, turret

FAIRY = ("forest", "birch_forest", "cherry", "plains", "mushroom", "jungle", "lush_caves", "dark_forest")
DARK = ("dark_forest", "pale_garden", "swamp", "taiga", "mountains", "forest", "snowy", "soul_valley", "crimson_forest")
HOME, MANSION, CRYPT = "village/village_plains_house", "woodland_mansion", "simple_dungeon"


# ---------------------------------------------------------------------------
# fairy tales
# ---------------------------------------------------------------------------
@kind("mushroom_house", FAIRY)
def mushroom_house(b: Build) -> None:
    n = b.pick(1, 2, 3)
    for i in range(n):
        cx, cz = ((0, 0), (10, -3), (-10, -4))[i]
        r, h = ((b.pick(3, 4, 4), b.pick(5, 9, 10)), (3, 5), (3, 6))[i]
        q = r + (3 if i == 0 else 2)
        cap = "red_mushroom_block" if i != 1 else "brown_mushroom_block"
        rooms = turret(b, cx, cz, r, 0, h, "mushroom_stem", B.full(b.style.floor), 5, "yellow_stained_glass_pane")
        for y in range(0, q):              # the cap
            w = math.sqrt(max(0, 1 - (y / q) ** 2)) * q
            b.disc(cx, cz, w, h + y, h + y, cap, inner=max(-1, w - 1.6) if y else r)
            b.disc(cx, cz, w - 1.6, h + y, h + y, "air", keep=True) if y and w > 2 else None
        b.disc(cx, cz, r, h, h, B.full(b.style.floor)), b.disc(cx, cz, 1.4, h + q - 1, h + q - 1, cap)
        for a in range(0, 360, 60):        # spots
            for f, up in ((.92, .32), (.62, .74)):
                t = math.radians(a + 40 * (up > .5))
                y = h + round(q * up)
                for w in (q + 1, q, q - 1, q - 2, q - 3, q - 4):
                    x, z = cx + round(math.cos(t) * w * f), cz + round(math.sin(t) * w * f)
                    if b.get(x, y, z).name == cap:
                        b.set(x, y, z, "white_wool")
                        break
        b.door(cx, 1, cz + r), b.set(cx + 1, 3, cz + r, "shroomlight")
        furnish(rooms[0], ["crafting_table", "furnace", "chest:" + HOME, "plant:red_mushroom", "bed"] if len(rooms) == 1 else ["crafting_table", "furnace", "barrel:" + HOME, "plant:red_mushroom"])
        for room in rooms[1:]:
            furnish(room, ["bed", "chest:" + HOME, "plant:brown_mushroom", "bookshelf"])
    b.entry = (0, b.pick(4, 5, 5))
    surroundings(b, 2, trees=1)


@kind("candy_house", FAIRY)
def candy_house(b: Build) -> None:
    """Gingerbread, icing and sticks of sugar."""
    icing = b.rng.choice(("pink", "light_blue", "lime", "magenta"))
    dress(b, base="bricks", dye=icing, dye2="white", floor="cherry", trim="quartz_block", roof="bricks", glass="yellow_stained_glass_pane", post="cherry", light="lantern")
    w, d = b.pick((8, 7), (10, 9), (14, 11))
    ginger = [("brown_terracotta", 5), ("packed_mud", 1)]
    rooms = house(b, 0, 0, w, d, b.pick(1, 1, 2), 3, "side", wall=ginger, posts=False)
    sweets = ("red", "yellow", "lime", "light_blue", "magenta", "orange")
    for (x, y, z), s in list(b.cells.items()):                # the roof is chocolate under icing
        if y > b.eaves and s.name.startswith("brick"):
            if s.name == "brick_stairs":
                b.set(x, y, z, "pink_concrete" if icing == "pink" else icing + "_concrete")
                if b.chance(.16) and b.empty(x, y + 1, z):
                    b.set(x, y + 1, z, b.rng.choice(sweets) + "_carpet")
            else:
                b.set(x, y, z, icing + "_concrete")
        elif s.name == "stripped_cherry_log":
            b.set(x, y, z, "white_concrete")
    for x in (0, w):                       # canes at the corners
        for z in (0, d):
            for y in range(1, b.eaves + 1):
                b.set(x, y, z, "red_concrete" if y % 2 else "white_concrete")
    for x in range(1, w):
        for y in range(3, b.eaves, 3):
            if b.get(x, y, d).name in ("brown_terracotta", "packed_mud") and x % 2:
                b.set(x, y, d, b.rng.choice(sweets) + "_glazed_terracotta")
    for i, x in enumerate((-2, w + 2)):    # a lollipop on both sides, canes by the way
        high = b.pick(5, 6, 7)
        b.fill(x, 0, d + 2, x, high, d + 2, "white_concrete")
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) < 4:
                    b.set(x + dx, high + 2 + dy, d + 2, sweets[(max(abs(dx), abs(dy)) + i * 3) % 6] + "_concrete" if max(abs(dx), abs(dy)) != 1 else "white_concrete")
    m = w // 2
    for s in (-2, 2):
        for y in range(1, 4):
            b.set(m + s, y, d + 4, "white_concrete" if y % 2 else "red_concrete")
        b.set(m + s, 0, d + 4, "white_concrete")
        b.set(m + s + (1 if s < 0 else -1), 4, d + 4, "red_concrete"), b.set(m + s, 4, d + 4, "white_concrete")
    furnish(rooms[0], ["lamp", "counter:cake", "smoker", "chest:" + HOME, "table:cake", "barrel:" + HOME, "honey_block", "plant:pink_tulip", *(["bed"] if len(rooms) == 1 else [])])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "bed", "chest:" + HOME, "rug", "slime_block"])
    surroundings(b, 3, trees=1, lamps=0)


@kind("teapot_house", FAIRY)
def teapot_house(b: Build) -> None:
    dye = b.rng.choice(("light_blue", "pink", "yellow", "lime"))
    r = b.pick(5, 6, 8)
    china, mark = "white_concrete", dye + "_concrete"
    cy = round(r * .85)
    blob(b, 0, cy, 0, r, r * .95, r, china, hollow=.9)
    b.disc(0, 0, r - 1.5, 0, 0, mark), b.disc(0, 0, r - 2.4, 0, 0, B.full(b.style.floor))
    for x, y, z in [p for p in b.cells if p[1] < 0]:
        b.drop(x, y, z)
    for x, y, z in [p for p, s in b.cells.items() if s.name == china]:       # a painted band
        if y in (cy, cy + 1) and (round(math.degrees(math.atan2(z, x))) // 15 + y) % 2:
            b.set(x, y, z, mark)
    top = cy + round(r * .95)
    b.disc(0, 0, r * .55, top, top, mark), b.disc(0, 0, r * .35, top + 1, top + 1, mark), b.set(0, top + 2, 0, "gold_block")
    for t in range(0, 41):                 # the spout and the handle
        t /= 40
        blob(b, -r - 4 * t, cy - 2 + (r * .95) * t ** 1.5, 0, 1.5 - .9 * t, 1.3 - .6 * t, 1.5 - .9 * t, mark, keep=True)
        a = -math.pi / 2 + math.pi * t
        blob(b, r - .5 + math.cos(a) * 3.4, cy + math.sin(a) * r * .55, 0, .5, .5, .5, mark, keep=True)
    x, y = -r - 4, cy - 2 + round(r * .95)
    b.set(x, y + 1, 0, "campfire[lit=true]") if B.is_full(b.get(x, y, 0).name) else None
    floors = [0] if b.size == "small" else [0, cy]
    k, rooms = int(r * .6), []
    for y in floors:
        if y:
            for x in range(-r, r + 1):
                for z in range(-r, r + 1):
                    if b.empty(x, y, z) and math.hypot(x, z) < r - .6:
                        b.set(x, y, z, B.full(b.style.floor))
        rooms.append(Room(b, -k, -k, k, k, y + 1, 3))
        rooms[-1].keep(0, k, 1), rooms[-1].keep(-k, -k, 1)
    if len(floors) > 1:
        for y in range(1, cy + 1):
            b.set(-k, y, -k, b.post()), b.set(-k, y, -k + 1, "ladder[facing=south]")
    furnish(rooms[0], ["table:cake", "smoker", "chest:" + HOME, "tank", "counter", "plant:pink_tulip", "bed:" + dye])
    if rooms[1:]:
        furnish(rooms[1], ["bed:" + dye, "bed:" + dye, "chest:" + HOME, "bookshelf", "plant:allium"])
    z = max(z for (x, y, z), s in b.cells.items() if x == 0 and y == 2 and s != B.AIR)
    b.fill(-1, 0, r - 2, 1, 0, z + 1, mark), b.fill(-1, 1, z, 1, 3, z, mark), b.fill(0, 1, r - 3, 0, 2, z, "air"), b.door(0, 1, z)
    for x, y in ((-r // 2, cy + 1), (r // 2, cy + 1)):                       # round windows
        q = max((z for (a, h, z), s in b.cells.items() if a == x and h == y and s != B.AIR), default=0)
        for dx in (0, 1):
            for dy in (0, 1):
                if b.get(x + dx, y + dy, q) != B.AIR:
                    b.set(x + dx, y + dy, q, "yellow_stained_glass")
    b.entry = (0, z + 2)
    surroundings(b, 2, trees=1)


@kind("boot_house", FAIRY)
def boot_house(b: Build) -> None:
    """There was an old woman who lived in a shoe."""
    dye = b.rng.choice(("brown", "red", "green", "blue"))
    leather, sole = dye + "_terracotta", "dark_oak_planks"
    r, h, long = b.pick((3, 9, 7), (4, 13, 10), (5, 18, 13))
    for z in range(-r, long + 1):          # the foot
        t = max(0, z) / long
        high = round(h * .55 * (1 - t * t * .75)) if z > 0 else 0
        w = r + (.4 if t < .8 else -(t - .8) * 6)
        for x in range(-r - 1, r + 2):
            if abs(x) <= w and (z > 0 or math.hypot(x, z) <= r + .4):
                b.set(x, 0, z, sole)
                for y in range(1, high + 1):
                    b.set(x, y, z, leather if abs(x) > w - 1 or y >= high or z >= long - 1 else "air")
    b.disc(0, 0, r + 1, 0, 0, sole)
    rooms = turret(b, 0, 0, r, 0, h, leather, B.full(b.style.floor), 5, "yellow_stained_glass_pane")
    b.disc(0, 0, r, 0, 0, sole)
    b.fill(-r + 2, 1, r - 1, r - 2, 3, r + 1, "air")
    b.disc(0, 0, r + 1, h, h, "white_wool" if dye != "red" else "yellow_wool", inner=r - .9)
    cone(b, 0, 0, r - .5, h + 1, b.style.roof if b.style.roof in B.WITH_STAIRS else "spruce", b.style.trim, 1.1)
    for i, y in enumerate(range(round(h * .5) + 1, h - 1, 2)):               # laces
        for x in range(-2, 3):
            if b.get(x, y, r).name == leather and abs(x) < r:
                b.set(x, y, r, "white_wool" if (x + i) % 2 == 0 else leather)
    for z in range(2, long - 2, 3):
        for s in (-1, 1):
            x = next((x for x in range(r + 1, 0, -1) if b.get(s * x, 2, z).name == leather), None)
            if x:
                b.set(s * x, 2, z, "yellow_stained_glass_pane")
    x = max(x for (x, y, z), s in b.cells.items() if z == 1 and y == 1 and s.name == leather)
    b.set(x, 0, 1, sole), b.door(x, 1, 1, "west"), b.set(x - 1, 1, 1, "air"), b.set(x - 1, 2, 1, "air"), b.set(x + 1, 0, 1, sole)
    rooms[0].keep(x - 1, 1, 1)
    long_room = Room(b, -r + 1, 2, r - 1, long - 3, 1, 2)
    long_room.keep(0, 2, 1)
    furnish(rooms[0], ["crafting_table", "barrel:" + HOME])
    furnish(long_room, ["bed", "bed", "chest:" + HOME, "furnace", "plant:poppy", "bed", "barrel:" + HOME, "bookshelf"])
    for room in rooms[1:]:
        furnish(room, ["bed", "chest:" + HOME, "plant:dandelion", "bookshelf"])
    b.entry = None
    surroundings(b, 3, trees=1)


@kind("fairy_castle", FAIRY)
def fairy_castle(b: Build) -> None:
    """Slender towers with pointed hats."""
    top, wall = b.rng.choice((("purpur_block", "white_concrete"), ("dark_prismarine", "white_concrete"), ("cherry", "calcite"), ("prismarine_bricks", "smooth_quartz")))
    gold, floor = "gold_block", B.full(b.style.floor)
    k = b.pick(4, 6, 8)
    spots = [(0, -k + 1, 3, b.pick(13, 17, 19))] + [(s * k, z, 2, b.pick(8, 10, 12) + (z < 0) * 2) for s in (-1, 1) for z in ((k,) if b.size == "small" else (-k, k))]
    b.fill(-k, 0, -k, k, 0, k, "smooth_quartz")
    for x, z0, z1 in ((-k, -k, k), (k, -k, k)):
        b.fill(x, 1, z0, x, 5, z1, wall)
    b.fill(-k, 1, k, k, 5, k, wall), b.fill(-k, 1, -k, k, 5, -k, wall)
    battlement(b, -k, -k, k, k, 6, "quartz_block")
    b.fill(-1, 1, k, 1, 4, k, "air"), b.set(-1, 4, k, "quartz_stairs[facing=west,half=top]"), b.set(1, 4, k, "quartz_stairs[facing=east,half=top]")
    things = [["throne", "chest:" + MANSION, "bookshelf"], ["bed:pink", "chest:" + HOME, "plant:pink_tulip"], ["enchanting_table", "bookshelf", "chest:stronghold_library"], ["bed:purple"]]
    for i, (cx, cz, r, h) in enumerate(spots):
        rooms = turret(b, cx, cz, r, 0, h, wall, floor, 5, "pink_stained_glass_pane")
        b.disc(cx, cz, r, h - 1, h - 1, gold if i == 0 else "pink_concrete", inner=r - .9)
        end = cone(b, cx, cz, r, h + 1, top, "smooth_quartz", 2.1 if i else 1.8)
        b.set(cx, end, cz, "pink_banner[rotation=0]" if b.empty(cx, end + 1, cz) else gold)
        if i == 0:
            b.fill(cx, 1, cz + r, cx, 2, cz + r, "air"), b.door(cx, 1, cz + r)
            for room, what in zip(rooms, things):
                furnish(room, [w for w in what if w != "throne"])
        else:                              # doors from the yard
            z = cz + (1 if cz < 0 else -1) * r
            b.fill(cx, 1, z, cx, 2, z, "air")
            if z == cz - r:                # the ladder hangs on that wall
                s = -1 if cx > 0 else 1
                b.fill(cx, 1, z, cx, 2, z, wall), b.fill(cx + s * r, 1, cz, cx + s * r, 2, cz, "air")
    b.set(0, 1, k // 2, "smooth_quartz") if b.size == "large" else None
    for x in (-k + 3, k - 3):
        b.set(x, 0, 1, "grass_block" if not b.style.cold else "smooth_quartz")
        b.set(x, 1, 1, "pink_tulip" if not b.style.cold else "air")
    b.set(2, 6, k, "quartz_block"), b.set(-2, 6, k, "quartz_block")
    b.entry = (0, k + 1)
    surroundings(b, 2, trees=1)


@kind("beanstalk", FAIRY)
def beanstalk(b: Build) -> None:
    """A stalk up to a cloud with somebody's gold on it."""
    high, r = b.pick(18, 23, 25), b.pick(1.4, 1.9, 2.4)
    green = [("green_terracotta", 3), ("lime_terracotta", 2), ("green_wool", 1)]
    for t in range(0, high * 4):
        y = t / 4
        for k in (0, math.pi):
            a = y * .42 + k
            blob(b, math.cos(a) * r, y, math.sin(a) * r, 1, .7, 1, green, keep=True)
    leaf = "azalea_leaves" if b.style.tree[1] == "azalea" else B.leaves(b.style.tree[0]) if b.style.tree[0] not in ("mushroom",) else "oak_leaves"
    for i, y in enumerate(range(3, high - 2, 2)):               # leaves to climb on
        a = i * 1.9
        for t in range(2, 6):
            x, z = round(math.cos(a) * t), round(math.sin(a) * t)
            side = 1 if t in (3, 4) else 0
            for s in range(-side, side + 1):
                b.set(x + round(-math.sin(a) * s), y + (t > 3), z + round(math.cos(a) * s), leaf, keep=True)
    b.fill(0, 0, 0, 0, high, 0, "green_terracotta")
    for y in range(1, high + 2):
        b.set(0, y, 1, "ladder[facing=south]"), b.set(0, y, 0, "green_terracotta"), b.set(0, y, 2, "air") if 3 > y else None
    q = b.pick(5, 7, 10)                   # the cloud
    for x, z, w in ((0, 0, q), (-q * .6, q * .4, q * .6), (q * .6, -q * .4, q * .6), (q * .5, q * .5, q * .5)):
        blob(b, x, high, z, w, 1.4, w, [("white_wool", 4), ("white_concrete", 1)], keep=True)
    y = high + 2
    b.fill(-2, y, -2, 2, y, 2, "air")
    for x, h, z in [p for p in b.cells if p[1] > high]:
        if b.get(x, h, z).name in ("white_wool", "white_concrete"):
            b.drop(x, h, z)
    b.disc(0, 0, q - 2, high, high, "white_wool", keep=True)
    b.fill(0, high - 2, 1, 0, high + 1, 1, "ladder[facing=south]"), b.set(0, high + 1, 0, "green_terracotta"), b.fill(0, high + 1, 2, 0, high + 2, 2, "air")
    for x, z, what in ((-2, -1, "gold_block"), (2, -1, "hay_block[axis=y]"), (3, 0, "gold_block")):
        b.set(x, high + 1, z, what) if B.is_full(b.get(x, high, z).name) else None
    b.chest(-2, high + 1, 0, "east", "buried_treasure")
    b.set(2, high + 2, -1, "turtle_egg[eggs=1]")
    if b.size != "small":                  # a harp and a little arch
        for s in (-2, 2):
            b.fill(s, high + 1, -4, s, high + 3, -4, "smooth_quartz") if B.is_full(b.get(s, high, -4).name) else None
        b.fill(-2, high + 4, -4, 2, high + 4, -4, "smooth_quartz_slab[type=bottom]")
    b.disc(0, 0, 4, 0, 0, [("moss_block", 2), (b.style.ground, 2)], keep=True)
    b.entry = None
    surroundings(b, 3, lamps=0)


@kind("dragon_nest", (*FAIRY, "mountains", "badlands", "basalt", "end", "snowy"))
def dragon_nest(b: Build) -> None:
    """Eggs and gold on top of a crag."""
    r, high = b.pick(6, 8, 10), b.pick(8, 12, 16)
    stone = rock(b)
    for y in range(0, high + 1):
        w = r * (1 - .45 * math.sin(math.pi * min(1, y / high) * .8)) + b.rng.uniform(-.3, .3)
        b.disc(0, 0, w, y, y, stone)
    n = r * .75
    wood = b.post("x"), b.post("z")
    for i in range(60):                    # twigs as thick as logs
        a = i * math.pi / 30
        for y, w in ((high + 1, n), (high + 2, n + .7)):
            x, z = round(math.cos(a) * w), round(math.sin(a) * w)
            b.set(x, y, z, wood[abs(math.cos(a)) > .7] if b.chance(.8) else "hay_block", keep=True)
    b.disc(0, 0, n - 1, high + 1, high + 1, "air"), b.disc(0, 0, n - 1, high, high, [("hay_block", 3), ("coarse_dirt", 1)])
    eggs = b.rng.sample(("lime", "purple", "red", "cyan"), 3)
    for i in range(b.pick(1, 2, 3)):
        a = i * 2.1 + .5
        x, z, q = math.cos(a) * n * .42 * (b.size != "small"), math.sin(a) * n * .42 * (b.size != "small"), b.pick(1, 1.2, 1.5)
        blob(b, round(x), high + 1 + q, round(z), q, q * 1.5, q, [(eggs[i] + "_terracotta", 3), (eggs[i] + "_concrete", 1)])
    for _ in range(b.pick(4, 8, 14)):
        x, z = b.rng.randint(-r, r), b.rng.randint(-r, r)
        if math.hypot(x, z) < n - 1.2 and b.empty(x, high + 1, z) and B.is_full(b.get(x, high, z).name):
            b.set(x, high + 1, z, b.rng.choice(("gold_block", "raw_gold_block", "light_weighted_pressure_plate", "bone_block[axis=x]")))
    for x, z in ((round(n) - 2, 0), (-round(n) + 2, 0), (0, -round(n) + 2)):
        if b.get(x, high + 1, z).name in ("air", "light_weighted_pressure_plate"):
            b.chest(x, high + 1, z, "south", "buried_treasure")
            break
    z1 = max(z for (x, y, z), s in b.cells.items() if x == 0 and y in (1, 2) and s != B.AIR)
    b.fill(0, 1, 3, 0, 2, z1, "air")       # a crack in the rock and a way up inside
    for y in range(1, high + 1):
        b.set(0, y, 3, "ladder[facing=south]"), b.set(0, y, 2, b.mix(stone))
    b.fill(0, high + 1, 3, 0, high + 2, 3, "air")
    b.entry = None
    surroundings(b, 2, lamps=0)


# ---------------------------------------------------------------------------
# tales of dread
# ---------------------------------------------------------------------------
def gloom(b: Build) -> None:
    hot = b.style.hot
    dress(b, wall="dark_oak_planks" if not hot else "crimson_planks", base="cobbled_deepslate" if not hot else "blackstone", roof="deepslate_tiles" if not hot else "polished_blackstone_bricks",
          trim="polished_blackstone_bricks", stone="deepslate_bricks" if not hot else "polished_blackstone_bricks", accent="polished_blackstone_bricks",
          floor="dark_oak" if not hot else "crimson", post="spruce" if not hot else "crimson", light="soul_lantern", dye="black", dye2="purple",
          glass=b.rng.choice(("orange", "yellow", "purple")) + "_stained_glass_pane")


@kind("haunted_house", DARK)
def haunted_house(b: Build) -> None:
    """A dark old villa with a crooked tower."""
    gloom(b)
    st = b.style
    w, d, floors = b.pick((8, 8, 1), (12, 9, 2), (15, 11, 2))
    rooms = house(b, 0, 0, w, d, floors, 4, "side", gap=4)
    m = w // 2
    k = b.pick(4, 5, 5)                    # the tower at the corner
    x0, z0 = w - 1, d - k + 2
    tall = b.top + b.pick(1, 2, 3)
    b.fill(x0, 0, z0, x0 + k, 1, z0 + k, b.aged(st.base)), b.fill(x0, 2, z0, x0 + k, tall, z0 + k, "air"), b.ring(x0, z0, x0 + k, z0 + k, 2, tall, st.wall)
    for x in (x0, x0 + k):
        for z in (z0, z0 + k):
            b.fill(x, 2, z, x, tall, z, b.post())
    mx, mz = x0 + k // 2, z0 + k // 2
    for y in range(3, tall - 1, 5):
        for x, z in ((mx, z0 + k), (x0 + k, mz)):
            b.fill(x, y, z, x, y + 1, z, st.glass)
        b.fill(x0 + 1, y - 2, z0 + 1, x0 + k - 1, y - 2, z0 + k - 1, B.full(st.floor)) if y > 3 else None
    b.fill(x0, 2, mz, x0, 3, mz, "air") if mz < d else b.fill(mx, 2, z0, mx, 3, z0, "air")
    b.fill(x0 + 1, 1, z0 + 1, x0 + k - 1, 1, z0 + k - 1, B.full(st.floor))
    top = hip(b, x0, z0, x0 + k, z0 + k, tall + 1, st.roof, st.trim, steep=True)
    b.set(mx, top + 1, mz, "lightning_rod[facing=up]")
    for y in range(2, tall - 2):
        b.set(x0 + 1, y, z0 + 1, "ladder[facing=south]"), b.set(x0 + 1, y, z0, B.full(st.floor))
    b.chest(x0 + k - 1, 2, z0 + 1, "west", MANSION)
    rooms[0].keep(x0 - 1, min(mz, d - 1), 1)
    furnish(rooms[0], ["lamp", "table", "shelf", "chest:" + MANSION, "cobweb", "note_block", "oven", "banner", "cobweb", "shelf"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "cobweb", "chest:" + MANSION, "shelf", "bed", "cobweb"])
    for _ in range(b.pick(3, 6, 10)):      # boards over some windows
        spots = [p for p, s in b.cells.items() if s.name == st.glass and p[1] < b.eaves]
        if spots:
            b.set(*b.rng.choice(spots), B.full(st.floor))
    for s in (-1, 1):
        b.set(m + 2 * s, 0, d + 4, B.full(st.base)), b.set(m + 2 * s, 1, d + 4, B.full(st.base)), b.set(m + 2 * s, 2, d + 4, "jack_o_lantern[facing=south]")
    surroundings(b, 3, trees=1, lamps=1)


@kind("witch_house", DARK)
def witch_house(b: Build) -> None:
    """Storeys that lean each their own way under a pointed hat."""
    gloom(b)
    st = b.style
    n, r = b.pick(1, 2, 3), b.pick(3, 3, 4)
    y, cx, cz, rooms, hatch = 0, 0, 0, [], None
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, b.aged(st.base))
    for i in range(n):
        b.fill(cx - r, y, cz - r, cx + r, y, cz + r, B.full(st.floor)), b.fill(cx - r, y + 1, cz - r, cx + r, y + 4, cz + r, "air")
        b.ring(cx - r, cz - r, cx + r, cz + r, y + 1, y + 4, [(st.wall, 5), ("spruce_planks" if not st.hot else "warped_planks", 1)])
        for x in (cx - r, cx + r):
            for z in (cz - r, cz + r):
                b.fill(x, y + 1, z, x, y + 4, z, b.post())
        for x, z in ((cx - r, cz), (cx + r, cz), (cx + 1, cz - r), *(((cx, cz + r),) if i else ())):
            b.set(x, y + 2, z, st.glass), b.set(x, y + 3, z, st.glass)
        rooms.append(Room(b, cx - r + 1, cz - r + 1, cx + r - 1, cz + r - 1, y + 1, 4))
        if hatch:                          # up from the storey below
            for yy in range(y - 4, y + 1):
                b.set(hatch[0], yy, hatch[1], "ladder[facing=south]"), b.set(hatch[0], yy, hatch[1] - 1, B.full(st.floor))
            rooms[-1].keep(*hatch), rooms[-2].keep(*hatch)
        if i < n - 1:
            nx, nz = cx + b.rng.choice((-1, 1)), cz + b.rng.choice((0, 1))
            hatch = (cx - r + 2, cz - r + 2) if nx > cx else (cx + r - 2, cz - r + 2)
            cx, cz = nx, nz
        y += 5
    q = r + 2                              # the hat
    b.fill(cx - q, y, cz - q, cx + q, y, cz + q, b.slab(st.roof)), b.fill(cx - r, y, cz - r, cx + r, y, cz + r, B.full(st.floor))
    for i in range(0, b.pick(7, 9, 9)):
        k = max(0, round((r + .5) * (1 - i / 7) ** 1.0))
        bend = max(0, i - 4) // 2
        b.fill(cx - k + bend, y + 1 + i, cz - k, cx + k + bend, y + 1 + i, cz + k, B.full(st.roof) if i != 1 else "purple_wool")
        if k > 1:
            b.fill(cx - k + 1 + bend, y + 1 + i, cz - k + 1, cx + k - 1 + bend, y + 1 + i, cz + k - 1, "air")
    b.set(0, 1, r, "air"), b.door(0, 1, r), rooms[0].keep(0, r - 1, 1)
    furnish(rooms[0], ["lamp", "water_cauldron[level=3]" if not st.hot else "lava_cauldron", "brewing_stand", "chest:" + CRYPT, "crafting_table", "cobweb", "plant:red_mushroom", *(["bed:black"] if n == 1 else [])])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed:black", "enchanting_table", "bookshelf", "chest:" + MANSION, "cobweb", "plant:brown_mushroom"])
    x = r + 3                              # a cauldron over a fire outside
    b.set(x, 0, 1, B.full(st.base)), b.set(x, 1, 1, "soul_campfire[lit=true]"), b.set(x, 2, 1, "water_cauldron[level=3]" if not st.hot else "lava_cauldron")
    b.set(x, 0, 3, B.full(st.base)), b.set(x, 1, 3, "carved_pumpkin[facing=south]")
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=2, lamps=1)


@kind("vampire_castle", DARK)
def vampire_castle(b: Build) -> None:
    gloom(b)
    st = b.style
    stone = b.aged(st.stone)
    w, d, h = b.pick((4, 5, 7), (6, 7, 9), (8, 9, 11))
    b.fill(-w, 0, -d, w, 0, d, stone), b.fill(-w, 1, -d, w, h, d, "air"), b.ring(-w, -d, w, d, 1, h, stone)
    b.fill(-w + 1, 0, -d + 1, w - 1, 0, d - 1, "polished_blackstone"), b.fill(-1, 1, -d + 2, 1, 1, d - 1, "red_carpet")
    for z in range(-d + 3, d - 2, 3):      # tall red windows
        for x in (-w, w):
            b.fill(x, 3, z, x, h - 3, z, "red_stained_glass_pane")
    gable(b, -w, -d, w, d, h + 1, st.roof, st.trim, stone, along="z", over=0)
    towers = [(s * w, d, 3 if b.size == "large" else 2, h + b.pick(4, 5, 5)) for s in (-1, 1)] + ([(0, -d, 3, h + b.pick(0, 8, 8))] if b.size != "small" else [])
    for cx, cz, r, tall in towers:
        rooms = turret(b, cx, cz, r, 0, tall, stone, B.full(st.floor), 6, "red_stained_glass_pane")
        b.disc(cx, cz, r + 1, tall, tall, B.full(st.trim), inner=r - .9)
        cone(b, cx, cz, r, tall + 1, st.roof, st.trim, 1.9)
        furnish(rooms[-1], ["bed:red", "chest:" + MANSION, "bookshelf"])
        if cz == d:                        # a door from the hall
            s = -1 if cx > 0 else 1
            b.fill(cx, 1, cz - r, cx, 2, cz - r, b.mix(stone))
            b.fill(cx + s, 1, cz - r, cx + s, 2, cz - 1, "air")
        else:
            b.fill(cx - 1, 1, cz + r - 1, cx + 1, 2, cz + r, "air")
    b.fill(-1, 1, d, 1, 4, d, stone), b.door(0, 1, d), b.set(0, 4, d, "red_stained_glass_pane")
    z = -d + (4 if b.size != "small" else 2)
    for x in (-2, 2):
        b.set(x, 1, z, "soul_campfire[lit=true]") if x < 0 else b.set(x, 1, z, "candle[candles=4,lit=true]")
    b.set(0, 1, z, "polished_blackstone_stairs[facing=north]"), b.set(0, 1, z + 2, "deepslate_tile_stairs[facing=south,half=top]"), b.set(0, 1, z + 3, "deepslate_tile_stairs[facing=north,half=top]")
    b.set(0, 1, z + 2, "dark_oak_planks" if not st.hot else "crimson_planks"), b.set(0, 1, z + 3, "dark_oak_planks" if not st.hot else "crimson_planks"), b.set(0, 2, z + 2, "wither_skeleton_skull[rotation=8]")
    room = Room(b, -w + 1, -d + 1, w - 1, d - 1, 1, h - 1)
    for zz in range(-d, d):
        room.keep(0, zz, 1)
    for cx, cz, r, _ in towers[:2]:        # the way to the doors of the towers
        for x in range(min(cx, 0), max(cx, 0) + 1):
            for z in range(cz - r - 2, cz):
                room.keep(x, z)
    furnish(room, ["chest:" + MANSION, "shelf", "banner:red", "banner:red", "shelf", "chest:" + CRYPT, "cobweb", "banner:black"])
    b.lamp(0, h, 0, hanging=True), b.fill(-w + 1, h + 1, 0, w - 1, h + 1, 0, B.full(st.floor), keep=True)
    b.entry = (0, d + 1)
    surroundings(b, 2, trees=2)


@kind("gothic_cathedral", (*DARK, "plains"))
def gothic_cathedral(b: Build) -> None:
    dress(b, stone="deepslate_bricks" if b.style.key in ("dark_forest", "pale_garden") else "polished_blackstone_bricks" if b.style.hot else "stone_bricks", roof="deepslate_tiles" if not b.style.hot else "blackstone",
          trim="polished_blackstone_bricks", light="soul_lantern" if b.style.hot else "lantern", dye="red")
    st = b.style
    stone = b.aged(st.stone)
    w, long, h = b.pick((3, 13, 8), (4, 19, 11), (5, 23, 13))
    b.fill(-w, 0, 0, w, 0, long, stone), b.fill(-w, 1, 0, w, h, long, "air"), b.ring(-w, 0, w, long, 1, h, stone)
    b.fill(-w + 1, 0, 1, w - 1, 0, long - 1, [("polished_andesite", 1), ("polished_diorite", 1)] if not st.hot else "polished_blackstone")
    b.fill(0, 1, 3, 0, 1, long - 1, "red_carpet")
    dyes = b.rng.sample(("red", "blue", "yellow", "purple", "light_blue", "magenta"), 3)
    for z in range(2, long - 3, 4):        # pointed windows between buttresses
        for s in (-1, 1):
            for y in range(3, h - 1):
                b.set(s * w, y, z, dyes[y % 3] + "_stained_glass_pane"), b.set(s * w, y, z + 1, dyes[(y + 1) % 3] + "_stained_glass_pane") if y < h - 2 else None
            b.fill(s * (w + 1), 0, z + 2, s * (w + 1), h - 3, z + 2, stone), b.fill(s * (w + 2), 0, z + 2, s * (w + 2), h - 6, z + 2, stone)
            b.set(s * (w + 1), h - 2, z + 2, b.stair(st.stone, "west" if s > 0 else "east")), b.set(s * (w + 2), h - 5, z + 2, b.stair(st.stone, "west" if s > 0 else "east"))
    ridge = gable(b, -w, 0, w, long, h + 1, st.roof, st.trim, stone, along="z", over=0)
    tall, q = min(h + b.pick(5, 7, 9), 22), b.pick(2, 2, 3)
    for s in (-1, 1):                      # two towers in front
        cx, cz = s * w, long
        b.fill(cx - q, 0, cz - q, cx + q, tall, cz + q, "air"), b.ring(cx - q, cz - q, cx + q, cz + q, 0, tall, stone), b.fill(cx - q, 0, cz - q, cx + q, 0, cz + q, stone)
        b.fill(cx - q, h + 1, cz - q, cx + q, h + 1, cz + q, B.full(st.stone))
        for y in range(4, tall - 1, 5):
            for x, z in ((cx, cz + q), (cx + s * q, cz)):
                b.fill(x, y, z, x, min(y + 2, tall - 1), z, "air" if y > h else st.glass)
        b.set(cx, tall - 1, cz, "bell[attachment=ceiling,facing=north]"), b.fill(cx - q, tall, cz - q, cx + q, tall, cz + q, B.full(st.stone))
        end = min(8, 30 - tall)
        for i in range(end):
            k = max(0, round(q * (1 - i / (end - 1))))
            b.fill(cx - k, tall + 1 + i, cz - k, cx + k, tall + 1 + i, cz + k, B.full(st.roof))
    # the rose window and the door
    b.fill(-w + q + 1, 0, long, w - q - 1, h, long, stone)
    for x in range(-w + 1, w):
        for y in range(h - 5, h):
            if math.hypot(x, y - h + 3) < 2.3 and b.get(x, y, long) != B.AIR and abs(x) < w - q + 1:
                b.set(x, y, long, dyes[round(math.hypot(x, y - h + 3)) % 3] + "_stained_glass")
    b.fill(-1, 1, long, 1, 4, long, stone), b.set(0, 0, long, B.full(st.stone)), b.door(0, 1, long)
    room = Room(b, -w + 1, 1, w - 1, long - q - 1, 1, 6)
    for z in range(0, long + 1):
        room.keep(0, z)
        if 5 <= z <= long - q - 2 and z % 2:
            for x in range(1, w):
                for s in (-1, 1):
                    if b.empty(s * x, 1, z):
                        b.set(s * x, 1, z, b.stair(st.floor, "south")), room.keep(s * x, z)
    b.set(0, 1, 2, "smooth_quartz" if not st.hot else "polished_blackstone"), b.set(0, 2, 2, "candle[candles=4,lit=true]"), b.set(0, 1, 1, "gold_block"), b.set(0, 2, 1, "gold_block")
    furnish(room, ["chest:village/village_temple", "lectern", "banner:red", "banner:red", "chest:stronghold_library"])
    for z in range(5, long - q - 1, 6):    # lamps on long chains
        for y in range(h - 3, h + 1):
            b.set(0, y, z, "chain[axis=y]")
        b.fill(-w, h + 1, z, w, h + 1, z, b.post("x"), keep=True), b.lamp(0, h - 4, z, hanging=True)
    b.entry = (0, long + 1)
    surroundings(b, 2, trees=1)


@kind("crypt", (*DARK, "deep_dark"))
def crypt(b: Build) -> None:
    """A small temple of the dead with a cellar full of coffins."""
    gloom(b)
    if b.style.key == "soul_valley":
        dress(b, floor="warped")
    st = b.style
    stone = b.aged(st.stone)
    w, d = b.pick((3, 4), (4, 5), (6, 7))
    deep = -6
    b.fill(-w, deep, -d, w, 0, d, stone), b.fill(-w + 1, deep + 1, -d + 1, w - 1, -2, d - 1, "air")
    b.fill(-w, 1, -d, w, 5, d, "air"), b.ring(-w, -d, w, d, 1, 5, stone)
    top = gable(b, -w, -d, w, d, 6, st.roof, st.trim, stone, along="z", over=1)
    for x in (-w - 1, w + 1):
        b.fill(x, 0, d + 1, x, 0, d + 1, B.full(st.stone))
    for s in (-1, 1):
        b.fill(s * (w - 1), 0, d + 1, s * (w - 1), 0, d + 2, B.full(st.stone)), b.fill(s * (w - 1), 1, d + 1, s * (w - 1), 4, d + 1, "polished_basalt[axis=y]")
        b.set(s * (w - 1), 1, d + 2, "soul_lantern[hanging=false]")
    b.door(0, 1, d, wood=st.floor)
    b.set(0, top + 1, d, "skeleton_skull[rotation=0]") if B.is_full(b.get(0, top, d).name) else None
    for y in range(deep + 1, 1):
        b.set(0, y, -d + 1, "ladder[facing=south]")
    b.set(0, 0, -d + 1, st.floor + "_trapdoor[facing=south,half=top,open=true]"), b.set(0, 0, -d, B.full(st.stone))
    for z in range(-d + 3, d - 1, 3):      # coffins above and below
        for s in (-1, 1):
            for y in (deep + 1, *((1,) if w > 3 else ())):
                for x in (w - 1, w - 2):
                    b.set(s * x, y, z, "polished_deepslate" if not st.hot else "polished_blackstone"), b.set(s * x, y + 1, z, b.slab("polished_deepslate" if not st.hot else "polished_blackstone"))
                b.set(s * (w - 1), y + 1, z, "polished_deepslate" if not st.hot else "polished_blackstone"), b.set(s * (w - 1), y + 2, z, b.rng.choice(("skeleton_skull[rotation=0]", "candle[candles=2,lit=true]", "air")))
    b.chest(0, deep + 1, d - 1, "north", CRYPT), b.chest(w - 1, deep + 1, -d + 1, "south", "stronghold_corridor") if w > 3 else None
    b.set(0, deep + 1, 0, "soul_campfire[lit=true]")
    for x, y, z in ((-w + 1, -2, d - 1), (w - 1, -2, -d + 1), (-w + 1, 5, -d + 1), (w - 1, 5, d - 1)):
        b.set(x, y, z, "cobweb")
    b.set(-w + 1, 1, -d + 1, "bone_block[axis=y]"), b.set(w - 1, 1, -d + 1, "decorated_pot[facing=south]")
    b.entry = (0, d + 1)
    surroundings(b, 4)
    for x in range(-14, 15):               # graves around
        for z in range(-12, 14, 3):
            if x % 3 == 0 and free(b, x, z, 0, 3) and free(b, x, z + 1, 0, 3) and abs(x) > 2 and b.chance(.7):
                b.set(x, 1, z, b.rng.choice(("mossy_cobblestone_wall", "stone_brick_wall", "cobblestone_wall")) if not st.hot else "blackstone_wall")


@kind("haunted_tree", DARK)
def haunted_tree(b: Build) -> None:
    """A dead tree with a face and lanterns on its arms."""
    r, high = b.pick(1.8, 2.5, 3.2), b.pick(11, 16, 20)
    hot = b.style.hot
    wood = "stripped_crimson_hyphae" if b.style.key == "crimson_forest" else "bone_block" if hot else "pale_oak_wood" if b.style.key == "pale_garden" else "dark_oak_wood"
    for i in range(high * 2):              # a twisted trunk
        y = i / 2
        t = y / high
        x, z = math.sin(t * 5) * r * .6, math.cos(t * 4) * r * .4
        q = r * (1.25 - t) if y > 2 else r * 1.35
        blob(b, x, y, z, max(.4, q), .8, max(.4, q), wood)
    for i in range(b.pick(4, 6, 8)):       # roots
        a = i * 6.28 / b.pick(4, 6, 8) + .3
        line(b, (math.cos(a) * r, 2, math.sin(a) * r), (math.cos(a) * r * 2.6, 0, math.sin(a) * r * 2.6), wood)
    ends = []
    for i in range(b.pick(4, 6, 9)):       # bare arms
        a, t = i * 2.4, .5 + .45 * i / b.pick(4, 6, 9)
        y = high * t
        p = (math.sin(t * 5) * r * .6, y, math.cos(t * 4) * r * .4)
        reach = high * .42 * (1.35 - t)
        q = (p[0] + math.cos(a) * reach, y + reach * .35, p[2] + math.sin(a) * reach)
        e = (q[0] + math.cos(a + .8) * reach * .45, q[1] + reach * .5, q[2] + math.sin(a + .8) * reach * .45)
        line(b, p, q, wood), line(b, q, e, wood)
        ends.append(tuple(round(v) for v in q))
    for x, y, z in ends:
        if b.empty(x, y - 1, z) and b.empty(x, y - 2, z) and y > 4:
            b.set(x, y - 1, z, "chain[axis=y]"), b.set(x, y - 2, z, "soul_lantern[hanging=true]")
    fy = b.pick(4, 5, 6)                   # the face looks south
    def face(x, y, what):
        z = max((z for (px, py, z), s in b.cells.items() if px == x and py == y and s.name == wood and z > -1), default=None)
        if z is not None:
            b.set(x, y, z, what)
    for s in (-1, 1):
        face(s, fy + 1, "shroomlight"), face(s * 2, fy + 2, "shroomlight") if r > 2 else None
        face(s, fy - 2, "black_concrete"), face(2 * s, fy - 1, "black_concrete") if r > 2 else None
    face(0, fy - 2, "black_concrete"), face(0, fy, "black_concrete") if r > 2 else None
    x = round(r) + 2
    b.set(x, 0, 2, B.full(b.style.base)), b.chest(x, 1, 2, "south", CRYPT), b.set(-x, 0, 2, B.full(b.style.base)), b.set(-x, 1, 2, "skeleton_skull[rotation=0]")
    b.entry = None
    surroundings(b, 3, lamps=0)


@kind("reaper", (*DARK, "end", "deep_dark", "basalt"))
def reaper(b: Build) -> None:
    """Death in a hood, as high as a tower."""
    k = b.pick(1, 1.45, 1.9)
    robe = [("black_concrete", 4), ("coal_block", 1), ("black_wool", 2)]
    for i in range(round(11 * k) + 1):
        t = i / (11 * k)
        q = k * (3.6 - 1.7 * t)
        for x in range(-9, 10):
            for z in range(-7, 8):
                if (x / q) ** 2 + (z / (q * .75)) ** 2 <= 1.05 + .16 * math.sin(math.atan2(z, x) * 9):
                    b.set(x, i, z, b.mix(robe))
    sy = round(11 * k)
    blob(b, 0, sy, 0, 3 * k, 1.6 * k, 1.7 * k, robe)                          # shoulders
    hy = sy + round(3 * k)
    blob(b, 0, hy, -.3 * k, 2 * k, 2.4 * k, 2 * k, robe)                      # the hood with nothing but eyes in it
    blob(b, 0, hy - .2, 1.6 * k, 1.2 * k, 1.5 * k, 1.1 * k, "air")
    front = max((z for (x, y, z), s in b.cells.items() if x == 0 and y == hy and s != B.AIR), default=0)
    b.fill(-1, hy - 1, front, 1, hy, front, "black_concrete")
    for s in (-1, 1):
        b.set(s * 1, hy, front, "pearlescent_froglight[axis=y]" if b.style.key == "end" else "redstone_block")
    for s in (-1, 1):                      # sleeves and hands of bone
        elbow, hand = (s * 3.6 * k, sy - 3 * k, 1.5 * k), (s * (3.4 if s > 0 else 2) * k, sy - 3.2 * k, 3.6 * k)
        line(b, (s * 2.6 * k, sy, 0), elbow, "black_concrete", r=.8 * k), line(b, elbow, hand, "black_wool", r=.7 * k)
        x, y, z = (round(v) for v in hand)
        b.fill(x, y, z, x, y + 1, z + 1, "bone_block[axis=y]")
    x, z = round(3.4 * k), round(3.6 * k) + 1
    tall = min(30, hy + round(3 * k))      # the scythe
    b.fill(x, 0, z, x, tall, z, "dark_oak_log[axis=y]" if not b.style.hot else "crimson_stem[axis=y]")
    for i in range(round(6 * k)):
        t = i / (6 * k)
        for w in range(max(1, round(1.6 * k * (1 - t)))):
            b.set(x - i, tall - round(2.6 * k * t * t) - w, z, "iron_block" if w else "smooth_quartz")
    b.disc(0, 0, round(5 * k), 0, 0, [("polished_deepslate", 3), ("cobbled_deepslate", 2)], keep=True)
    b.set(-round(4 * k), 0, 3, "polished_deepslate"), b.chest(-round(4 * k), 1, 3, "south", CRYPT)
    for a in range(5):
        x, z = round(math.cos(a * 1.26) * 4.4 * k), round(math.sin(a * 1.26) * 4.4 * k)
        if b.empty(x, 1, z) and (x, 0, z) in b.cells:
            b.set(x, 1, z, "soul_lantern[hanging=false]")
    b.entry = None
    surroundings(b, 2, lamps=0)
