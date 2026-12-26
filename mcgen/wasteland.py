"""After the end of the world: scrap, rust and whoever is left."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .modern import car
from .parts import Room, furnish, surroundings
from .places import LAND
from .shapes import blob, dress, land, line, shell

WASTES = tuple(b for b in LAND if b not in ("cherry", "mushroom", "beach"))
STUFF, ARMS = "abandoned_mineshaft", "simple_dungeon"
RUST = "waxed_weathered_cut_copper"
JUNK = [("waxed_weathered_copper", 3), ("waxed_exposed_copper", 2), ("light_gray_terracotta", 3), ("brown_terracotta", 2), ("iron_block", 1), ("gray_concrete", 2), ("stripped_spruce_wood", 1)]
ASPHALT = [("gray_concrete", 5), ("cobbled_deepslate", 1), ("gravel", 1)]


def worn(b: Build) -> None:
    dress(b, wall="light_gray_terracotta", base="cobblestone", roof=RUST, trim=RUST, stone="cobblestone", accent=RUST, dye="orange", dye2="gray", light="lantern", flat=True, glass="gray_stained_glass_pane", path="gravel")


def drum(b: Build, x, z, fire: bool = False) -> None:
    """A steel drum, perhaps with a fire in it."""
    b.set(x, 0, z, "gravel"), b.set(x, 1, z, "cauldron" if not fire else "waxed_weathered_copper")
    if fire:
        b.set(x, 2, z, "campfire[lit=true]")


def tyre(b: Build, x, z, n: int = 1) -> None:
    b.set(x, 0, z, "gravel"), b.fill(x, 1, z, x, n, z, "black_concrete")


@kind("scrap_shelter", WASTES)
def scrap_shelter(b: Build) -> None:
    """A hut of whatever was lying around."""
    worn(b)
    w, d, n = b.pick((7, 6, 1), (10, 8, 1), (13, 10, 2))
    y = 0
    for i in range(n):
        x1, z1 = w - i * 4, d - i * 2
        room = shell(b, 0, y, 0, x1, y + 5, z1, JUNK, [("spruce_planks", 3), ("cobblestone", 1)] if not i else "spruce_planks", "spruce_planks")
        for x in range(-1, x1 + 2):        # a sheet of rust with holes for a roof
            for z in range(-1, z1 + 2):
                b.set(x, y + 5 + (x > x1 // 2), z, b.mix([("waxed_weathered_copper", 3), ("waxed_oxidized_copper", 1), ("waxed_exposed_copper", 2)])) if b.chance(.96) or 0 < x < x1 else None
        for x, z in ((x1 // 3, 0), (0, z1 // 2), (x1, z1 // 2)):
            b.set(x, y + 2, z, "iron_bars"), b.set(x + (1 if z == 0 else 0), y + 2, z + (0 if z == 0 else 1), "iron_bars")
        m = x1 // 2
        if i == 0:
            b.fill(m - 1, 1, d, m + 1, 3, d, "waxed_weathered_copper"), b.door(m, 1, d, wood="spruce"), room.keep(m, d - 1, 1)
        else:
            for yy in range(1, y + 1):
                b.set(1, yy, 1, "ladder[facing=south]")
            low.keep(1, 1, 1), room.keep(1, 1, 1)
            b.set(m, y + 1, z1, "air"), b.set(m, y + 2, z1, "air")
        low = room
        furnish(room, ["bed:brown", "chest:" + STUFF, "crafting_table", "barrel:" + STUFF, "smoker", "cobweb", "stack:" + STUFF, "bed:gray", "anvil", "chest:" + ARMS][:b.pick(6, 8, 8)])
        b.set(m, y + 4, z1 // 2, "lantern[hanging=true]")
        y += 5
    top = y + 1
    b.fill(1, top, d // 4, 1, top + 3, d // 4, "iron_bars"), b.set(1, top + 4, d // 4, "lightning_rod[facing=up]")
    for i in range(b.pick(1, 2, 3)):       # props that lean on the walls
        z = 1 + i * 3
        line(b, (w + 3, 0, z), (w + 1, 3, z), "stripped_spruce_log[axis=y]", keep=True)
    drum(b, m + 3, d + 3, True), tyre(b, m - 3, d + 3, 2), tyre(b, m - 4, d + 3)
    b.entry = (m, d + 1)
    surroundings(b, 3, lamps=0)


@kind("bus_home", WASTES)
def bus_home(b: Build) -> None:
    worn(b)
    long, w = b.pick(11, 14, 18), 4
    paint = b.rng.choice(("yellow", "orange", "red", "light_blue"))
    b.fill(-1, 0, -1, long + 1, 0, w + 1, ASPHALT)
    for x in range(0, long + 1):
        for z in range(0, w + 1):
            for y in range(1, 6):
                edge = z in (0, w) or x in (0, long)
                if y == 1:
                    b.set(x, y, z, "polished_deepslate")
                elif y == 5:
                    b.set(x, y, z, paint + "_concrete" if not edge or b.chance(.8) else "waxed_weathered_copper")
                elif edge:
                    pane = y == 4 or y == 3
                    b.set(x, y, z, (paint + "_concrete" if b.chance(.75) else "waxed_weathered_copper") if not pane or (x % 3 == 0 and z in (0, w)) else b.rng.choice(("gray_stained_glass", "gray_stained_glass", "spruce_planks", "iron_bars")))
                else:
                    b.set(x, y, z, "air")
    b.fill(0, 5, 0, long, 5, 0, paint + "_terracotta"), b.fill(0, 5, w, long, 5, w, paint + "_terracotta")
    for x in (2, 3, long - 3, long - 2):   # flat tyres
        for z in (0, w):
            b.set(x, 1, z, "black_concrete")
    b.set(long, 2, 1, "yellow_stained_glass"), b.set(long, 2, w - 1, "yellow_stained_glass"), b.fill(long + 1, 1, 1, long + 1, 1, w - 1, "iron_block")
    m = long - 4
    b.set(m, 1, w, "polished_deepslate"), b.set(m, 1, w + 1, "cobblestone_stairs[facing=north]"), b.set(m, 0, w + 1, "gravel")
    b.fill(m, 4, w, m, 4, w, paint + "_concrete"), b.door(m, 2, w, wood="spruce")
    room = Room(b, 1, 1, long - 1, w - 1, 2, 3)
    for x in range(1, long):
        room.keep(x, 2)
    room.keep(m, w - 1)
    b.set(long - 1, 2, 1, "spruce_stairs[facing=west]"), b.set(long - 1, 3, 1, "air"), room.keep(long - 1, 1)
    furnish(room, ["bed:gray", "chest:" + STUFF, "smoker", "crafting_table", "barrel:" + STUFF, "bed:brown", "bookshelf", "plant:cactus", "chest:" + ARMS, "seat", "seat"][:b.pick(7, 9, 11)])
    b.set(long // 2, 4, 2, "lantern[hanging=true]")
    y = 6                                  # a lookout on the roof, under a cloth
    if b.size != "small":
        for x in (2, 6):
            for z in (0, w):
                b.fill(x, y, z, x, y + 2, z, "spruce_fence")
        b.fill(2, y + 3, 0, 6, y + 3, w, [("brown_wool", 2), ("gray_wool", 1)]), b.set(3, y, 1, "barrel[facing=up]"), b.set(5, y, 1, "spruce_stairs[facing=north]")
        for yy in range(1, 6):
            b.set(-1, yy, 2, "ladder[facing=west]")
    for i in range(b.pick(1, 2, 3)):       # a wall of wrecks
        car(b, 2 + i * 5, 1, -6, b.rng.choice(("brown", "light_gray", "orange")))
        b.fill(2 + i * 5, 0, -6, 3 + i * 5, 0, -3, "gravel")
    drum(b, 2, w + 3, True)
    for x in (0, 4):
        b.set(x, 0, w + 3, "gravel"), b.set(x, 1, w + 3, "spruce_stairs[facing=%s]" % ("west" if x == 0 else "east"))
    b.entry = (m, w + 2)
    surroundings(b, 2, lamps=0)


@kind("survivor_tower", WASTES)
def survivor_tower(b: Build) -> None:
    """A lookout nailed together from containers and poles."""
    worn(b)
    st = b.style
    r, tall = b.pick((2, 9), (3, 13), (4, 18))
    for x in (-r, r):
        for z in (-r, r):
            b.set(x, 0, z, "cobblestone"), b.fill(x, 1, z, x, tall + 3, z, "stripped_spruce_log[axis=y]")
    for y in range(4, tall, 5):            # platforms that do not quite match
        q = r - 1 if y % 2 else r
        b.fill(-r, y, -r, r, y, r, [("spruce_planks", 5), ("waxed_weathered_copper", 1), ("oak_planks", 2)])
        b.ring(-r, -r, r, r, y + 1, y + 1, [("spruce_fence", 4), ("iron_bars", 2)], keep=True)
        b.set(r - 1, y + 1, -r + 1, b.rng.choice(("barrel[facing=up]", "crafting_table", "tnt")))
    b.fill(-r - 1, tall, -r - 1, r + 1, tall, r + 1, JUNK), b.fill(-r, tall, -r, r, tall, r, "spruce_planks")
    b.ring(-r - 1, -r - 1, r + 1, r + 1, tall + 1, tall + 1, JUNK), b.fill(-r, tall + 1, -r, r, tall + 3, r, "air", keep=True)
    for s in range(-r - 1, r + 2, 2):      # spikes
        for x, z in ((s, -r - 1), (s, r + 1), (-r - 1, s), (r + 1, s)):
            b.set(x, tall + 2, z, "iron_bars")
    b.fill(-r - 1, tall + 4, -r - 1, r + 1, tall + 4, r + 1, [("waxed_weathered_copper", 3), ("waxed_oxidized_copper", 1)])
    for y in range(1, tall + 1):
        b.set(0, y, -r, "stripped_spruce_log[axis=y]"), b.set(0, y, -r + 1, "ladder[facing=south]")
    b.bed(r - 1, tall + 1, 0, "south", "brown"), b.chest(-r + 1, tall + 1, -r + 1, "south", ARMS), b.set(r - 1, tall + 1, -r + 1, "barrel[facing=up]"), b.set(0, tall + 3, 0, "lantern[hanging=true]")
    b.fill(-1, tall + 5, 0, -1, tall + 8, 0, "iron_bars"), b.set(-1, tall + 9, 0, "redstone_block")
    k = r + 4                              # a ring of stakes
    for i in range(b.pick(14, 20, 28)):
        a = i * 2 * math.pi / b.pick(14, 20, 28)
        x, z = round(math.cos(a) * k), round(math.sin(a) * k)
        if abs(x) > 1 or z < 0:
            b.set(x, 0, z, "coarse_dirt"), b.set(x, 1, z, "stripped_spruce_log[axis=y]"), b.set(x, 2, z, "spruce_fence" if i % 2 else "pointed_dripstone[thickness=tip,vertical_direction=up]")
    b.set(1, 0, 1, "gravel"), b.barrel(1, 1, 1, "up", STUFF)
    b.entry = (0, k)
    surroundings(b, 2, lamps=0)


@kind("scrap_wall", WASTES)
def scrap_wall(b: Build) -> None:
    """The gate of a town that lets nobody in."""
    worn(b)
    half, h = b.pick((7, 6), (10, 8), (14, 10))
    g = b.pick(1, 2, 2)
    for x in range(-half, half + 1):
        top = h + b.rng.randint(-1, 1)
        b.fill(x, 0, 0, x, 0, 3, "gravel")
        for y in range(1, top + 1):
            b.set(x, y, 3, b.mix(JUNK) if (x // 3 + y // 3) % 3 else b.mix([("waxed_weathered_copper", 4), ("waxed_oxidized_copper", 1)]))
        b.set(x, top + 1, 3, "iron_bars" if x % 2 else "air") if x % 2 else None
        b.fill(x, h - 3, 1, x, h - 3, 2, "spruce_planks")
        if x % 4 == 0:
            b.fill(x, 1, 1, x, h - 4, 1, "stripped_spruce_log[axis=y]"), b.set(x, h - 2, 1, "spruce_fence")
        else:
            b.set(x, h - 2, 1, "spruce_fence")
    b.fill(-g, 1, 1, g, h - 4, 3, "air")   # a gate made of a car's hood and bars
    for x in range(-g, g + 1):
        b.fill(x, 1, 3, x, h - 4, 3, "iron_bars" if x else "waxed_weathered_copper")
    b.fill(0, 1, 3, 0, 2, 3, "air"), b.door(0, 1, 3, wood="spruce"), b.fill(-g, h - 3, 3, g, h - 3, 3, "polished_deepslate")
    for s in (-1, 1):                      # towers on both sides
        x = s * (g + 3)
        b.fill(x - 1, 1, 1, x + 1, h + 2, 3, JUNK), b.fill(x, 1, 2, x, h + 1, 2, "air"), b.fill(x - 1, h + 3, 1, x + 1, h + 3, 3, RUST), b.set(x, h + 4, 2, "campfire[lit=true]")
        b.fill(x, 1, 1, x, 2, 1, "air")
        for y in range(1, h - 2):
            b.set(x, y, 2, "ladder[facing=north]")
        b.fill(x, h - 2, 1, x, h - 1, 1, "air"), b.set(x, h - 3, 1, "spruce_planks"), b.set(x, h - 3, 2, "ladder[facing=north]"), b.fill(x, h - 2, 2, x, h - 1, 2, "air")
        b.set(x, h - 1, 4, "skeleton_wall_skull[facing=south]")
        b.fill(x - s, h - 2, 1, x - s, h - 1, 2, "air"), b.fill(x + s, h - 2, 1, x + s, h - 1, 2, "air")
    for x in range(-half + 1, half, 3):    # spikes and tyres before the wall
        if abs(x) > g + 1:
            b.set(x, 0, 5, "gravel"), b.set(x, 1, 5, "pointed_dripstone[thickness=tip,vertical_direction=up]" if x % 2 else "black_concrete")
    b.chest(half - 1, 1, 1, "north", ARMS), b.barrel(half - 2, 1, 1, "up", STUFF), b.set(-half + 1, 1, 1, "crafting_table")
    if b.size != "small":
        car(b, -half + 1, 1, 6, "brown", "x"), b.fill(-half + 1, 0, 6, -half + 4, 0, 7, "gravel")
    b.fill(-g, 0, 4, g, 0, 8, "gravel")
    b.entry = (0, 9)
    surroundings(b, 2, lamps=0)


@kind("crashed_plane", (*WASTES, "end"))
def crashed_plane(b: Build) -> None:
    """The front has dug itself in, the tail came off."""
    worn(b)
    r, long = b.pick((2, 14), (3, 20), (3, 25))
    paint = b.rng.choice(("red", "blue", "orange", "cyan"))
    cy = r
    m = round(long * .62)
    for z in range(0, long + 1):
        gap = z in (m, m + 1, m + 2)
        q = r * (1 if z > 3 else (.55 + z * .15)) * (1 if z < long - 5 else 1 - (z - long + 5) * .13)
        dx = 0 if z <= m else 2            # the tail lies a bit aside
        for x in range(-r - 1, r + 2):
            for y in range(-r - 1, r + 2):
                far = math.hypot(x, y)
                if far <= q + .3 and cy + y >= 0:
                    skin = far > q - .8 or z in (0,)
                    if gap and (skin or y > -r + 1):
                        if b.chance(.12) and y < 0:
                            b.set(x + dx, cy + y, z, "iron_bars")
                        continue
                    what = paint + "_concrete" if y == 0 else "gray_stained_glass" if y == 1 and z % 2 and z > 3 else "white_concrete" if b.chance(.88) else "waxed_exposed_copper"
                    b.set(x + dx, cy + y, z, what if skin else "light_gray_concrete" if y == -r + 1 else "air")
    for x in (-1, 0, 1):                   # the cockpit
        b.set(x, cy + 1, 1, "black_stained_glass") if not b.empty(x, cy + 1, 1) else None
    span = b.pick(6, 9, 12)
    for s, reach in ((-1, span), (1, span // 2)):              # one wing whole, one broken
        for t in range(r, reach + r - 2):
            for z in range(round(long * .3) + (t - r) // 2, round(long * .3) + 4):
                b.set(s * t, 1, z, "light_gray_concrete" if b.chance(.92) else "waxed_exposed_copper")
        b.fill(s * (r + 2), 0, round(long * .3) + 1, s * (r + 2), 1, round(long * .3) + 3, "polished_deepslate")
    z = long - 2                           # the fin
    for i in range(b.pick(3, 4, 5)):
        b.fill(2, cy + r - 1 + i, z - 1 + i // 2, 2, cy + r - 1 + i, z + 2 if i else z + 1, paint + "_concrete")
    b.fill(-1, cy, long - 1, 5, cy, long, "light_gray_concrete", keep=True)
    for z in range(3, m - 1, 2):
        for x in (-r + 1, r - 1):
            if b.empty(x, cy - r + 2, z) and B.is_full(b.get(x, cy - r + 1, z).name):
                b.set(x, cy - r + 2, z, paint.replace("cyan", "warped").replace("red", "mangrove").replace("orange", "acacia").replace("blue", "spruce") + "_stairs[facing=south]") if b.chance(.75) else None
    for x, z, table in ((0, 3, STUFF), (2, m + 5, ARMS)):
        y = next((y for y in range(0, 8) if b.empty(x, y, z)), 1)
        b.chest(x, y, z, "south", table)
    for i in range(b.pick(4, 7, 10)):      # wreckage and fire
        x, z = b.rng.randint(-r - 5, r + 5), b.rng.randint(0, long)
        if (x, 1, z) not in b.cells and (x, 0, z) not in b.cells:
            b.set(x, 0, z, "coarse_dirt"), b.set(x, 1, z, b.rng.choice(("white_concrete", "waxed_exposed_copper", "campfire[lit=true]", "iron_bars", "light_gray_concrete")))
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("broken_highway", WASTES)
def broken_highway(b: Build) -> None:
    worn(b)
    half, h, w = b.pick((8, 6, 2), (11, 8, 3), (14, 10, 3))
    for x in range(-half, half + 1):
        torn = 2 <= x <= b.pick(4, 5, 6)
        fallen = x > b.pick(4, 5, 6)
        drop = min(h - 1, round((x - b.pick(4, 5, 6)) * .7)) if fallen else 0
        for z in range(-w, w + 1):
            ragged = x in (1, b.pick(5, 6, 7)) and b.chance(.4)
            if torn or ragged:
                if b.chance(.25) and x == 2:
                    b.set(x, h, z, "iron_bars")
                continue
            y = h - drop
            b.set(x, y, z, b.mix(ASPHALT) if z or x % 3 == 0 else "yellow_concrete"), b.set(x, y - 1, z, "light_gray_concrete" if b.chance(.85) else "cobblestone")
            if abs(z) == w:
                b.set(x, y + 1, z, "light_gray_concrete" if b.chance(.7) else "stone_slab[type=bottom]")
    for x in sorted({*range(-half + 2, half, b.pick(6, 7, 8)), half - 2}):          # the pillars
        top = next((y for y in range(h, 0, -1) if (x, y - 1, 0) in b.cells and b.get(x, y - 1, 0) != B.AIR), 0)
        if top:
            for z in (-1, 0, 1):
                b.fill(x, 0, z, x, top - 1, z, "light_gray_concrete", keep=True), b.fill(x + 1, 0, z, x + 1, top - 2, z, [("light_gray_concrete", 3), ("cobblestone", 1)], keep=True)
    for _ in range(b.pick(6, 12, 18)):     # rubble below the gap
        x, z = b.rng.randint(0, 7), b.rng.randint(-w, w)
        b.set(x, 0, z, "gravel"), b.set(x, 1, z, b.rng.choice(("cobblestone", "light_gray_concrete", "gray_concrete", "cobblestone_slab[type=bottom]")), keep=True)
    car(b, -half + 1, h + 1, -1, "light_gray", "x")
    # a camp under the bridge
    b.set(-3, 0, 0, "gravel"), b.set(-3, 1, 0, "campfire[lit=true]"), b.set(-1, 0, -1, "gravel"), b.chest(-1, 1, -1, "south", STUFF), b.set(-1, 0, 1, "gravel"), b.barrel(-1, 1, 1, "up", ARMS)
    b.fill(-4, 0, -2, -3, 0, -2, "gravel"), b.bed(-4, 1, -2, "east", "gray") if b.empty(-4, 1, -2) and b.empty(-3, 1, -2) else None
    for yy in range(1, h + 1):
        b.set(-half - 1, yy, 0, "ladder[facing=west]"), b.set(-half, yy, 0, "light_gray_concrete", keep=True) if yy < h else None
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("dud_bomb", WASTES)
def dud_bomb(b: Build) -> None:
    """It came down and did nothing.  So far."""
    worn(b)
    r, k = b.pick((7, 1.6), (10, 2.3), (13, 3.2))
    high = b.pick(3, 4, 5)
    land(b, r, lambda x, z, far: high * max(0, math.sin(min(1, max(0, far - .35) / .65) * math.pi)) * .8, plants=.03)
    b.disc(0, 0, r * .4, 0, 0, [("coarse_dirt", 2), ("gravel", 1), ("magma_block", .2)])
    long = b.pick(7, 10, 14)
    paint = b.rng.choice(("green", "gray", "black"))
    lean = .35
    for i in range(long * 2 + 1):          # nose down, a little aslant
        y = i / 2
        t = y / long
        q = k * min(1, .45 + t * 1.8) * (1 if t < .75 else 1 - (t - .75) * 1.6)
        blob(b, y * lean, y + .5, 0, q, .8, q, "yellow_concrete" if .55 < t < .66 else "red_concrete" if t < .1 else paint + "_concrete", keep=False)
    y0 = long - 1
    for a in range(4):                     # fins
        dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[a]
        for t in range(0, round(k * 1.6) + 2):
            for y in range(y0 - 1, y0 + b.pick(2, 3, 4)):
                b.set(round(y * lean + dx * t), y, round(dz * t), "light_gray_concrete", keep=True)
    y = b.pick(3, 4, 6)                    # a hatch with wires and a light
    z = max((z for (x, yy, z), s in b.cells.items() if yy == y and x == round(y * lean) and s != B.AIR and s.name.endswith("_concrete")), default=0)
    b.set(round(y * lean), y, z, "redstone_lamp[lit=false]"), b.set(round(y * lean), y - 1, z, "observer[facing=south]")
    x = -round(r * .4)
    b.set(x, 1, 1, "air"), b.chest(x, 1, 1, "east", ARMS), b.set(x, 0, 1, "gravel"), b.set(x, 1, -1, "crafting_table"), b.set(x, 0, -1, "gravel")
    for a in range(0, 360, b.pick(60, 45, 36)):                # a fence with warning lights
        px, pz = round(math.cos(math.radians(a)) * (r + 1)), round(math.sin(math.radians(a)) * (r + 1))
        b.set(px, 0, pz, "gravel"), b.set(px, 1, pz, "yellow_concrete"), b.set(px, 2, pz, "black_concrete"), b.set(px, 3, pz, "lantern[hanging=false]" if a % 72 == 0 else "yellow_carpet")
    b.entry = None
    surroundings(b, 1, lamps=0)
