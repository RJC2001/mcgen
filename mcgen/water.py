"""What stands by the water, floats on it or lies at the bottom of the sea."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .modern import today
from .parts import Room, furnish, house, surroundings
from .shapes import blob, concrete, dress, line, shell, sign, waves

SEA = ("ocean", "beach")
CORALS = ("tube", "brain", "bubble", "fire", "horn")
WRECK, RUIN = "shipwreck_supply", "underwater_ruin_big"


def seabed(b: Build, margin: int = 2, life: float = .16) -> None:
    """Sand and gravel around, with plants of the sea."""
    x0, _, z0, x1, _, z1 = b.bounds()
    mx, mz = (max(0, min(margin, (32 - (hi - lo + 1)) // 2)) for lo, hi in ((x0, x1), (z0, z1)))
    x0, x1, z0, z1 = x0 - mx, x1 + mx, z0 - mz, z1 + mz
    cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0 + 1) / 2, (z1 - z0 + 1) / 2
    field = waves(b, 5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (abs((x - cx) / rx) ** 4 + abs((z - cz) / rz) ** 4) ** .25 > .93 + .1 * field(x, z) or (x, 0, z) in b.cells:
                continue
            b.set(x, 0, z, "gravel" if field(x + 30, z) > .6 or b.style.key == "frozen_ocean" else "sand")
            if (x, 1, z) not in b.cells and b.chance(life):
                sea_plant(b, x, 1, z)


def sea_plant(b: Build, x, y, z) -> None:
    what = b.rng.random()
    if what < .45:
        b.set(x, y, z, "seagrass")
    elif what < .7:
        tall = b.rng.randint(2, 6)
        for i in range(tall):
            if (x, y + i, z) in b.cells:
                break
            b.set(x, y + i, z, "kelp_plant")
        else:
            i = tall
        if i:
            b.set(x, y + i - 1, z, "kelp[age=25]")
    elif b.style.key == "frozen_ocean":    # too cold for corals
        b.set(x, y, z, "seagrass")
    elif what < .8:
        b.set(x, y, z, sign("sea_pickle", pickles=b.rng.randint(1, 4), waterlogged=True))
    else:
        c = b.rng.choice(CORALS)
        b.set(x, y, z, sign(c + b.rng.choice(("_coral", "_coral_fan")), waterlogged=True))


def flood(b: Build) -> None:
    """Lets the sea in: what was air inside is left as it is found."""
    for p in [p for p, s in b.cells.items() if s.name == "air" and p[1] > 0]:
        b.drop(*p)


def boat(b: Build, x, y, z, wood: str, along: str = "x") -> None:
    """A rowing boat."""
    for t in range(4):
        for s in (0, 1):
            px, pz = (x + t, z + s) if along == "x" else (x + s, z + t)
            if t in (0, 3):
                b.set(px, y, pz, b.stair(wood, {("x", 0): "east", ("x", 3): "west", ("z", 0): "south", ("z", 3): "north"}[along, t], "top"))
            else:
                b.set(px, y, pz, b.slab(wood))


@kind("stilt_house", ("beach", "ocean", "swamp", "mangrove", "jungle", "lush_caves"), "surface")
def stilt_house(b: Build) -> None:
    st = b.style
    w, d = b.pick((6, 6), (8, 7), (12, 8))
    dress(b, flat=False, wall=B.full(st.floor) if st.wall.endswith("concrete") else st.wall)
    rooms = house(b, 0, 0, w, d, b.pick(1, 1, 2), 3, b.rng.choice(("side", "hip")), lift=2)
    for x in range(-3, w + 4):             # a deck on posts instead of a foundation
        for z in range(-1, d + 6):
            b.drop(x, 0, z), b.drop(x, 1, z)
            if not (0 <= x <= w and 0 <= z <= d):
                b.set(x, 2, z, B.full(st.floor))
                b.set(x, 3, z, "air", keep=True) if b.empty(x, 3, z) else None
    for z in range(d + 1, d + 4):
        b.set(w // 2, 3, z, "air")
    edge = [(x, z) for x in range(-3, w + 4) for z in range(-1, d + 6) if x in (-3, w + 3) or z in (-1, d + 5)]
    for x, z in edge:
        if abs(x - w // 2) > 1 or z < d:
            b.set(x, 3, z, b.fence())
    for x in range(-3, w + 4, max(3, (w + 6) // 3)):
        for z in range(-1, d + 6, 3):
            b.fill(x, -5, z, x, 1, z, b.post())
    furnish(rooms[0], ["lamp", "bed", "counter", "chest:village/village_fisher", "barrel:village/village_fisher", "table", "oven", "plant"])
    for r in rooms[1:]:
        furnish(r, ["lamp", "bed", "shelf", "chest:village/village_fisher"])
    for i in range(3):                     # stairs into the water
        b.fill(w // 2 - 1, 2 - i, d + 6 + i, w // 2 + 1, 2 - i, d + 6 + i, b.stair(st.floor, "north"))
    boat(b, w - 1, 0, d + 7, st.floor)
    for x in (-3, w + 3):
        b.lamp(x, 4, d + 5)
    b.set(-2, 3, d + 2, "barrel[facing=up]"), b.set(-2, 3, d + 3, "composter")


@kind("water_mill", ("plains", "forest", "birch_forest", "taiga", "cherry", "swamp", "savanna", "dark_forest"))
def water_mill(b: Build) -> None:
    st = b.style
    w, d, r = b.pick((6, 7, 3), (8, 8, 4), (10, 10, 5))
    rooms = house(b, 0, 0, w, d, b.pick(1, 2, 2), 3, "side", stone_first=True, lift=1)
    furnish(rooms[0], ["stonecutter", "lamp", "hay_block", "stack:village/village_plains_house", "chest:village/village_plains_house", "barrel:village/village_plains_house"])
    for room in rooms[1:]:
        furnish(room, ["bed", "chest:village/village_plains_house", "lamp", "shelf"])
    x, cz, cy = w + 2, d // 2, r
    for zz in range(-3, d + 4):            # the stream
        for xx in range(w + 1, w + 5):
            bank = xx in (w + 1, w + 4)
            b.set(xx, 0, zz, B.full(st.base) if bank else "water")
            b.set(xx, -1, zz, "gravel" if not bank else B.full(st.base)), b.set(xx, -2, zz, st.under)
    for zz in (-3, d + 3):
        b.fill(w + 2, 0, zz, w + 3, 0, zz, B.full(st.base))
    for y in range(-1, 2 * r + 1):         # the wheel
        for z in range(cz - r, cz + r + 1):
            far = math.hypot(y - cy, z - cz)
            if abs(far - r) < .55:
                b.set(x, y, z, B.full(st.trim if st.trim in B.WOODS else st.floor))
                b.set(x + 1, y, z, b.slab(st.floor, "top" if y > cy else "bottom"))
            elif far < r and (y == cy or z == cz or (abs(y - cy) == abs(z - cz))):
                b.set(x, y, z, b.fence())
    b.fill(w + 1, cy, cz, x + 1, cy, cz, b.post("x"))
    b.fill(w + 4, 1, cz, w + 4, cy, cz, b.post()), b.set(x + 1, cy, cz, b.post("x"))
    surroundings(b, 2, trees=1)


@kind("pier", SEA + ("swamp", "snowy", "taiga"), "surface")
def pier(b: Build) -> None:
    st = b.style
    long, w = b.pick(14, 20, 28), b.pick(1, 1, 2)
    b.fill(-w, 1, 0, w, 1, long, B.full(st.floor))
    end = b.pick(3, 4, 6)
    b.fill(-end, 1, long - 2 * end + 2, end, 1, long, B.full(st.floor))
    for z in range(0, long + 1, 4):
        for x in (-w, w):
            b.fill(x, -5, z, x, 2, z, b.post())
            if z % 8 == 0:
                b.set(x, 3, z, b.fence()), b.lamp(x, 4, z)
    for x in (-end, end):
        for z in (long - 2 * end + 2, long):
            b.fill(x, -5, z, x, 2, z, b.post()), b.set(x, 3, z, b.fence()), b.lamp(x, 4, z)
    z = long - end + 1                     # a hut for bait and tackle
    q = b.pick(1, 2, 2)
    b.fill(-q, 2, z - q, q, 4, z + q, "air")
    for x in (-q, q):
        for zz in (z - q, z + q):
            b.fill(x, 2, zz, x, 4, zz, b.fence())
    for i in range(q + 2):
        k = q + 1 - i
        for x in range(-k, k + 1):
            for zz in range(z - k, z + k + 1):
                if max(abs(x), abs(zz - z)) == k:
                    b.set(x, 5 + i, zz, concrete(st.dye if (x + zz) % 2 else st.dye2).replace("concrete", "wool"))
    b.barrel(-q, 2, z, "up", "village/village_fisher"), b.chest(q, 2, z, "west", "village/village_fisher")
    b.set(0, 2, z - q, b.stair(st.floor, "south", "top"))
    boat(b, w + 2, 0, 5, st.floor, "z")
    if b.size != "small":
        boat(b, -w - 3, 0, 9, st.trim if st.trim in B.WOODS else "dark_oak", "z")
    for x, zz in ((end, z), (-end, z + 2)):
        b.set(x, 2, zz, b.rng.choice(("barrel[facing=up]", "composter", "hay_block")))


@kind("yacht", SEA, "surface")
def yacht(b: Build) -> None:
    today(b)
    st = b.style
    half, w = b.pick(8, 11, 15), b.pick(2, 3, 4)
    accent = concrete(st.dye)

    def wide(z, y):
        t = z / half
        return w * (1 - max(0, t) ** 2.2) * (1 if y >= 0 else .8 + y * .15)
    for z in range(-half, half + 1):
        for y in range(-2, 3):
            q = wide(z, y)
            if q < .4 and y < 0:
                continue
            for x in range(-round(q), round(q) + 1):
                rim_ = abs(x) == round(q) or z == -half or y == -2 or y < 1 and ((x, y - 1, z) not in b.cells or wide(z + 1, y) < .4)
                if y == 2:
                    b.set(x, 2, z, "white_concrete" if rim_ else B.full("birch"))
                else:
                    b.set(x, y, z, (accent if y == 0 else "white_concrete" if y > 0 else "blue_concrete") if rim_ else "air")
            if y == 2 and z > half // 2:
                b.set(-round(q), 3, z, "iron_bars"), b.set(round(q), 3, z, "iron_bars")
    q = w - 1
    room = shell(b, -q, 2, -half + 3, q, 6, half // 2 - 1, "white_concrete", B.full("birch"), "white_concrete")
    for z in range(-half + 4, half // 2 - 1):
        if z % 3:
            for x in (-q, q):
                b.set(x, 4, z, "black_stained_glass")
    b.fill(-q + 1, 4, half // 2 - 1, q - 1, 5, half // 2 - 1, "black_stained_glass")
    b.door(0, 3, -half + 3, "south", wood="birch")
    room.keep(0, -half + 4)
    furnish(room, ["bed:light_blue", "counter", "chest:" + WRECK, "table", "jukebox", "plant", "bed:white", "lamp"])
    if b.size != "small":
        shell(b, -q + 1, 6, -half + 5, q - 1, 9, 0, "white_concrete", B.full("birch"), "white_concrete")
        b.fill(-q + 2, 8, 0, q - 2, 8, 0, "black_stained_glass"), b.fill(-q + 1, 8, -half + 6, -q + 1, 8, -1, "black_stained_glass")
        b.fill(q - 1, 8, -half + 6, q - 1, 8, -1, "black_stained_glass")
        b.fill(0, 7, -half + 5, 0, 8, -half + 5, "air")
        for y in range(3, 7):
            b.set(q, y, -half + 2, "ladder[facing=north]")
        b.set(q, 6, -half + 3, "white_concrete")
        b.set(0, 10, -2, "iron_block"), b.fill(0, 11, -2, 0, 12, -2, "iron_bars"), b.set(0, 13, -2, "lightning_rod[facing=up]")
    b.fill(-1, 3, -half + 1, 1, 3, -half + 1, b.stair("smooth_quartz", "south"))
    b.set(0, 3, half - 2, "bell[attachment=floor,facing=south]")


@kind("oil_rig", ("ocean",), "surface")
def oil_rig(b: Build) -> None:
    today(b)
    r, deck, deep = b.pick(6, 8, 11), b.pick(4, 5, 5), b.pick(4, 5, 6)
    for x in (-r + 1, r - 1):
        for z in (-r + 1, r - 1):
            b.fill(x, -deep, z, x, deck - 1, z, "yellow_concrete")
            b.fill(x, -deep, z, x, 0, z, "polished_deepslate")
            b.set(x, 1, z, "red_concrete")
    for s in (-r + 1, r - 1):              # braces between the legs
        for t in range(-r + 2, r - 1):
            y = 1 + round(abs(t) / r * (deck - 3))
            b.set(t, y, s, "gray_concrete"), b.set(s, y, t, "gray_concrete")
    b.fill(-r, deck, -r, r, deck, r, "light_gray_concrete")
    b.ring(-r, -r, r, r, deck, deck, "yellow_concrete"), b.ring(-r, -r, r, r, deck + 1, deck + 1, "iron_bars")
    tall = b.pick(10, 13, 17)              # the derrick
    cx = -r // 2 + 1
    for i in range(tall):
        q = 2 if i < tall * .5 else 1
        for x in (-q, q):
            for z in (-q, q):
                b.set(cx + x, deck + 1 + i, z, "red_concrete" if i // 3 % 2 else "white_concrete")
        if i % 3 == 0:
            b.ring(cx - q, -q, cx + q, q, deck + 1 + i, deck + 1 + i, "iron_bars", keep=True)
    b.fill(cx - 1, deck + tall + 1, -1, cx + 1, deck + tall + 1, 1, "iron_block")
    b.fill(cx, -deep, 0, cx, deck + tall, 0, "polished_basalt[axis=y]")
    x0 = 1 if b.size != "small" else 2     # where the crew lives
    floors = b.pick(1, 2, 2)
    for i in range(floors):
        room = shell(b, x0, deck + i * 4, -r + 1, r - 1, deck + 4 + i * 4, -1, "white_concrete", "light_gray_concrete")
        for x in range(x0 + 1, r - 1, 2):
            b.set(x, deck + 2 + i * 4, -1, "light_blue_stained_glass")
        for y in range(deck + 1, deck + 4 * floors):
            b.set(x0 + 1, y, -r + 2, "ladder[facing=south]") if floors > 1 else None
        room.keep(x0 + 1, -r + 2, 1)
        if i == 0:
            b.door((x0 + r) // 2, deck + 1, -1, wood="iron")
            b.set((x0 + r) // 2 + 1, deck + 2, 0, "stone_button[face=wall,facing=south]")
            room.keep((x0 + r) // 2, -2)
        furnish(room, ["bed:orange", "bed:orange", "chest:" + WRECK, "furnace", "table", "lamp", "chest:village/village_toolsmith"])
    q, top = b.pick(2, 3, 4), deck + 4 * floors
    b.disc((x0 + r) // 2, -r // 2, q, top + 1, top + 1, "gray_concrete")
    b.disc((x0 + r) // 2, -r // 2, q, top + 1, top + 1, "yellow_concrete", inner=q - .8)
    for x, z in ((r - 2, r - 2), (r - 2, r - 5), (r - 5, r - 2)):          # tanks
        b.fill(x - 1, deck + 1, z - 1, x, deck + 3, z, "orange_concrete" if (x + z) % 2 else "light_blue_concrete")
    line(b, (-r + 1, deck + 1, r - 1), (-r - 3, deck + 6, r + 3), "iron_bars")
    line(b, (-r + 1, deck + 1, r - 1), (-r - 3, deck + 6, r + 3), "gray_concrete")
    b.set(-r - 3, deck + 7, r + 3, "netherrack"), b.set(-r - 3, deck + 8, r + 3, "fire")
    for y in range(-1, deck + 1):
        b.set(r + 1, y, 3, "ladder[facing=east]"), b.set(r, y, 3, "yellow_concrete")


@kind("submarine", SEA, "surface")
def submarine(b: Build) -> None:
    half, r = b.pick(8, 11, 14), b.pick(2.4, 3, 3.6)
    hull = b.rng.choice(("yellow_concrete", "yellow_concrete", "gray_concrete", "red_concrete"))
    trim = "white_concrete" if hull != "yellow_concrete" else "light_gray_concrete"
    today(b, wall=hull)
    cy, R = -math.ceil(r) + 1, math.ceil(r)
    for z in range(-half, half + 1):
        t = abs(z) / half
        q = r * (1 - max(0, t - .55) ** 2 * 3.4) if z > 0 else r * (1 - max(0, t - .4) ** 2 * 2.2)
        for x in range(-R - 1, R + 2):
            for y in range(cy - R - 1, cy + R + 2):
                d = math.hypot(x, y - cy)
                if d <= q + .3:
                    shell_ = d > q - .8 or abs(z) >= half - 1
                    b.set(x, y, z, (trim if z % 6 == 0 or y == cy else hull) if shell_ else "polished_andesite" if y == cy - R + 1 else "air")
    for z in range(-half + 4, half - 3, 3):
        for x in (-round(r), round(r)):
            b.set(x, cy + 1, z, "light_blue_stained_glass")
    for x, y in ((0, 0), (-1, 0), (1, 0), (0, 1)):                          # the eye in the bow
        for z in range(half, half - 5, -1):
            if (x, cy + y, z) in b.cells and not b.empty(x, cy + y, z):
                b.set(x, cy + y, z, "light_blue_stained_glass")
                break
    top = cy + round(r)
    b.fill(-1, top, -3, 1, top + 3, 1, hull), b.fill(0, top - 1, -2, 0, top + 2, 0, "air")   # the tower with a hatch
    b.fill(-1, top + 3, -3, 1, top + 3, 1, trim)
    b.set(0, top + 3, -2, "iron_trapdoor[facing=south,half=top,open=false]")
    for y in range(cy - R + 2, top + 3):
        b.set(0, y, -2, "ladder[facing=south]")
        b.set(0, y, -3, hull)
    b.fill(0, top + 4, 0, 0, top + 5, 0, "iron_bars"), b.set(0, top + 6, 0, "iron_block"), b.set(0, top + 6, 1, "black_stained_glass")
    for s in (-1, 1):                      # fins and the screw
        b.fill(s, cy, -half - 1, s * (R - 1), cy, -half + 2, trim), b.fill(0, cy + s, -half - 1, 0, cy + s * (R - 1), -half + 1, trim)
        b.set(s, cy + s, -half - 2, "waxed_cut_copper"), b.set(s, cy - s, -half - 2, "waxed_cut_copper")
    b.set(0, cy, -half - 1, "iron_block"), b.set(0, cy, -half - 2, "waxed_copper_block")
    room = Room(b, -R + 2, -half + 4, R - 2, half - 5, cy - R + 2, 2)
    for z in range(-half + 4, half - 4):
        room.keep(0, z)
    furnish(room, ["bed:blue", "chest:" + WRECK, "furnace", "bed:blue", "cartography_table", "barrel:" + WRECK, "crafting_table", "jukebox", "brewing_stand"])
    b.set(0, cy - R + 2, half - 5, "lectern[facing=north]")
    b.set(0, cy + R - 2, half - 7, "sea_lantern"), b.set(0, cy + R - 2, -half + 5, "sea_lantern")


@kind("sea_dome", ("ocean",), "seabed")
def sea_dome(b: Build) -> None:
    """Glass over a dry garden with a house at the bottom of the sea."""
    dress(b, base="prismarine_bricks", wall="white_concrete", roof="dark_prismarine", trim="prismarine_bricks", floor="birch", post="birch",
          dye="light_blue", dye2="white", stone="prismarine_bricks", accent="dark_prismarine", flat=False, path="gravel",
          ground="grass_block", under="dirt", plants=("dandelion", "short_grass", "cornflower", "oxeye_daisy"), tree=("birch", "birch"))
    r = b.pick(7, 10, 13)
    b.disc(0, 0, r, 0, 0, "grass_block")
    blob(b, 0, 0, 0, r, r * .9, r, "light_blue_stained_glass", hollow=.8)
    for p in [p for p in b.cells if p[1] < 0]:
        b.drop(*p)
    for (x, y, z), s in list(b.cells.items()):
        if s.name == "light_blue_stained_glass" and (x == 0 or z == 0 or y % 5 == 0 and y):
            b.set(x, y, z, "dark_prismarine" if x and z else "prismarine_bricks")
    crown = max(y for (x, y, z) in b.cells if x == z == 0)
    b.disc(0, 0, 2.3, crown - 1, crown - 1, "dark_prismarine")
    b.disc(0, 0, r - .6, 0, 0, "grass_block"), b.disc(0, 0, r + 1, 0, 0, "prismarine_bricks", inner=r - .7)
    q = b.pick(2, 3, 4)
    inside = {p for p in b.cells}
    rooms = house(b, -q, -q - 1, q, q - 1, 1, 3, "hip", over=1 if b.size != "small" else 0)
    for p in set(b.cells) - inside:
        b.drop(*p)
    furnish(rooms[0], ["bed", "chest:" + RUIN, "lamp", "counter", "furnace", "plant"])
    for x, z in ((-1, r), (0, r), (1, r)):
        b.fill(x, 0, z - 2, x, 3, z + 3, "prismarine_bricks")
    b.fill(0, 1, r - 2, 0, 2, r + 2, "air")                              # the lock with two doors
    for z in (r + 3, r):
        b.door(0, 1, z, wood="birch")      # iron ones would need buttons, and the sea washes those away
    b.set(-1, 1, r - 1, "prismarine_bricks"), b.set(0, 3, r + 1, "sea_lantern")
    for a in range(20):
        x, z = round(math.cos(a) * (r - 2.6)), round(math.sin(a * 1.7) * (r - 2.6))
        if b.get(x, 0, z).name == "grass_block" and b.empty(x, 1, z) and math.hypot(x, z) < r - 1.5:
            b.set(x, 1, z, b.rng.choice(("cornflower", "oxeye_daisy", "dandelion", "short_grass")))
    for x, z in ((-r + 3, 0), (r - 3, 0)):
        if b.size != "small":
            b.set(x, 1, z, b.fence()), b.set(x, 2, z, "sea_lantern")
    seabed(b, 2, .2)


@kind("sea_base", ("ocean",), "seabed")
def sea_base(b: Build) -> None:
    """Round cabins on legs, joined by glass corridors."""
    today(b, glass="cyan")
    r = b.pick(3, 4, 5)
    gap, y = r * 2 + 3, r + 2
    spots = [(0, 0), (gap, 0), (0, -gap), (gap, -gap)][:b.pick(2, 3, 4)]
    hull = b.rng.choice(("white_concrete", "orange_concrete", "yellow_concrete"))
    for cx, cz in spots:
        blob(b, cx, y, cz, r, r, r, hull, hollow=.9)
        for (px, py, pz) in [(cx + dx * r, y + dy, cz + dz * r) for dx, _, dz in B.SIDES.values() for dy in (0, 1)]:
            for s in (-1, 0, 1):
                b.set(px + (s if pz != cz else 0), py, pz + (s if px != cx else 0), "cyan_stained_glass")
        b.disc(cx, cz, r - 1, y - 2 if r > 3 else y - 1, y - 2 if r > 3 else y - 1, "light_gray_concrete")
        for x in (-1, 1):
            for z in (-1, 1):
                b.fill(cx + x * (r - 1), 0, cz + z * (r - 1), cx + x * (r - 1), y - 2, cz + z * (r - 1), "gray_concrete", keep=True)
        b.disc(cx, cz, 1, y + r, y + r, "sea_lantern")
    low = y - 2 if r > 3 else y - 1
    for cx, cz in spots:                   # corridors
        for dx, dz in ((1, 0), (0, -1)):
            if (cx + dx * gap, cz + dz * gap) in spots:
                for t in range(r - 1, gap - r + 2):
                    for w in (-1, 0, 1):
                        for h in range(0, 4):
                            x, z = cx + dx * t + abs(dz) * w, cz + dz * t + abs(dx) * w
                            if w == 0 and h in (1, 2):
                                b.set(x, low + h, z, "air")
                            elif r - 1 < t < gap - r + 1:
                                b.set(x, low + h, z, "light_gray_concrete" if h == 0 else "cyan_stained_glass", keep=True)
                                if h and b.get(x, low + h, z).name == "air":
                                    b.set(x, low + h, z, "cyan_stained_glass")
    uses = (["bed:cyan", "chest:" + RUIN, "plant"], ["brewing_stand", "chest:" + WRECK, "lectern"], ["furnace", "crafting_table", "chest:" + RUIN],
            ["enchanting_table", "bookshelf", "chest:buried_treasure"])
    k = max(1, int(r * .55))
    for (cx, cz), things in zip(spots, uses):
        room = Room(b, cx - k, cz - k, cx + k, cz + k, low + 1, 3)
        for t in range(-k, k + 1):
            room.keep(cx + t, cz), room.keep(cx, cz + t)
        furnish(room, things)
    # a hatch in the floor: the air keeps the water out
    b.set(0, low, 0, "iron_trapdoor[facing=south,half=top,open=false]")
    for yy in range(y - r - 1, low):
        if (0, yy, 0) in b.cells and not b.empty(0, yy, 0):
            b.set(0, yy, 0, "air")
    for yy in range(1, low):
        for x, z in ((-1, 0), (1, 0), (0, -1)):
            if yy >= y - r:
                b.set(x, yy, z, "gray_concrete")
        b.set(0, yy, 1, "gray_concrete"), b.set(0, yy, 0, sign("ladder", facing="north", waterlogged=True))
    seabed(b, 2, .25)


@kind("shipwreck", ("ocean", "beach"), "seabed")
def shipwreck(b: Build) -> None:
    from .sites import ship
    ship(b)
    cells, data = dict(b.cells), dict(b.data)
    b.cells.clear(), b.data.clear()
    lean, tilt = b.rng.choice((-.35, .35)), b.rng.uniform(.06, .12)
    hole = b.rng.randint(5, b.pick(8, 14, 18))
    top = b.pick(9, 13, 18)
    for (x, y, z), s in sorted(cells.items()):
        yy = y + round(x * lean) + round(z * tilt)
        if s.name == "air" or y > top or yy < -1 or "wool" in s.name and b.chance(.6):
            continue
        if (abs(z - hole) < 3 and x * lean < 0 and y > -1 or b.chance(.07 + .02 * max(0, y))) and s.name not in ("chest", "barrel"):
            continue
        if s.name in ("lantern", "soul_lantern", "campfire", "torch", "wall_torch", "ladder") or s.name.endswith(("_bed", "_door", "_carpet")):
            continue
        b.set(x, yy, z, s)
        if (x, y, z) in data:
            b.data[x, yy, z] = data[x, y, z]
    held = {p for p in b.cells if p[1] <= 0}                                # nothing hangs in the water
    edge = list(held)
    while edge:
        x, y, z = edge.pop()
        for p in ((x + i, y + j, z + k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)):
            if p in b.cells and p not in held:
                held.add(p), edge.append(p)
    for p in set(b.cells) - held:
        b.drop(*p)
    if not b.data:
        b.chest(0, 1 + round(hole * tilt), hole, "south", WRECK)
    b.chest(1, 1 + round(4 * tilt), 4, "south", "shipwreck_treasure")
    for (x, y, z), s in list(b.cells.items()):                              # what has grown on it
        if B.is_full(s.name) and (x, y + 1, z) not in b.cells and b.chance(.12) and s.name != "barrel":
            sea_plant(b, x, y + 1, z)
    for x, y, z in [p for p in b.cells if p[1] < 0]:
        b.set(x, y, z, "sand") if b.get(x, y, z).name.endswith("kelp") else None
    seabed(b, 3, .25)


@kind("sunken_temple", ("ocean",), "seabed")
def sunken_temple(b: Build) -> None:
    w, d, h = b.pick((6, 8, 7), (8, 11, 9), (10, 14, 12))
    stone = [("prismarine_bricks", 4), ("prismarine", 3), ("mossy_stone_bricks", 1)]
    for i in range(3):
        b.fill(-w + i, i, -d + i, w - i, i, d - i, stone)
    b.fill(-w + 4, 2, -d + 4, w - 4, 2, d - 4, [("dark_prismarine", 3), ("prismarine", 1)])
    q, p = w - 3, d - 3
    for x in range(-q, q + 1):             # columns, some of them broken
        for z in range(-p, p + 1):
            if (x in (-q, q) and (z + p) % 3 == 0) or (z in (-p, p) and (x + q) % 3 == 0):
                tall = h if b.chance(.6) or z < -p + 2 else b.rng.randint(4, h - 1)
                b.fill(x, 3, z, x, tall, z, "quartz_pillar[axis=y]" if b.chance(.4) else "prismarine_bricks")
                if tall == h:
                    b.set(x, h, z, "chiseled_quartz_block")
    for x in range(-q - 1, q + 2):         # what is left of the roof
        for z in range(-p - 1, p + 2):
            if z < -p * .2 + 2 * math.sin(x):
                b.set(x, h + 1, z, b.mix(stone))
                if abs(x) < q - 1 and z < -p * .45:
                    b.set(x, h + 2, z, b.mix(stone))
                    if abs(x) < q - 3 or x == 0:
                        b.set(x, h + 3, z, b.slab("prismarine_bricks"))
    k, s0 = b.pick(1, 1, 2), -p + 3        # the god of the sea with a trident
    top = h - 1
    b.fill(-k, 3, s0 - 1, k, 3, s0 + 1, "dark_prismarine")
    b.fill(-1, 4, s0, 1, top - 3, s0, "oxidized_cut_copper"), b.fill(-2, top - 4, s0, 2, top - 3, s0, "oxidized_cut_copper")
    b.fill(0, top - 2, s0, 0, top - 1, s0, "oxidized_copper"), b.set(0, top, s0, "gold_block")
    b.fill(2, 4, s0 + 1, 2, top - 1, s0 + 1, "waxed_oxidized_copper"), b.set(2, top - 4, s0 + 1, "oxidized_cut_copper")
    for x in (1, 2, 3):
        b.set(x, top - 1, s0 + 1, "waxed_oxidized_copper")
        b.set(x, top, s0 + 1, "lightning_rod[facing=up,waterlogged=true]")
    for x in (-k - 1, k + 1):
        b.chest(x, 3, s0, "south", RUIN), b.set(x, 3, s0 + 2, "sea_lantern")
    for _ in range(b.pick(8, 14, 24)):     # fallen stones and growth
        x, z = b.rng.randint(-w + 1, w - 1), b.rng.randint(-d + 1, d - 1)
        for y in range(1, 5):
            if (x, y, z) not in b.cells:
                if b.chance(.4):
                    b.set(x, y, z, b.mix(stone))
                else:
                    sea_plant(b, x, y, z)
                break
    seabed(b, 2, .3)


@kind("giant_shell", ("ocean", "beach"), "seabed")
def giant_shell(b: Build) -> None:
    r = b.pick(5, 8, 12)
    back = -r // 2
    tones = b.rng.choice((("pink_terracotta", "white_terracotta"), ("calcite", "light_blue_terracotta"), ("purpur_block", "pink_concrete")))
    for x in range(-r - 1, r + 2):         # two fans hinged at the back
        for t in range(0, r * 2 + 2):
            a = math.atan2(x, t + 2)
            far = math.hypot(x, t + 2) - 2
            edge = (r * 1.55) * (1 - .55 * abs(a) ** 2) + .8 * math.cos(a * 14)
            if far > edge or abs(a) > 1.25:
                continue
            rib = tones[int((a + 2) * 7) % 2]
            bowl = 1.9 * (r / 8) * math.sin(math.pi * min(1, far / (r * 1.6)))
            b.set(x, 1 + max(0, round(1.6 - bowl)) - 1, back + t, rib)
            b.set(x, max(1, 1 + round(1.6 - bowl) - 1) - 1, back + t, rib)
            up, z = 2 + round(t * .8 + bowl), back + round(t * .55 - bowl * .6)
            b.set(x, up, z, rib), b.set(x, up - 1, z, "quartz_block")
    b.fill(-2, 0, back - 1, 2, 2, back, tones[0])
    q = b.pick(1, 1.6, 2.4)
    blob(b, 0, math.ceil(q), back + r * .8, q, q, q, "pearlescent_froglight[axis=y]")
    b.chest(2, 1, back + 2, "south", "buried_treasure") if b.size != "small" else b.chest(1, 1, back + 2, "south", "buried_treasure")
    seabed(b, 2, .35)


@kind("coral_reef", ("ocean", "beach"), "seabed")
def coral_reef(b: Build) -> None:
    r = b.pick(6, 10, 14)
    field = waves(b, 5)
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r
            if far < 1:
                h = round((1 - far ** 2) * 4 * field(x, z))
                for y in range(0, h + 1):
                    b.set(x, y, z, b.mix((("stone", 2), ("sand", 1), ("prismarine", .4), ("dead_horn_coral_block", .5))) if y else "sand")
    for _ in range(b.pick(9, 20, 36)):     # branches, brains, tables and tubes
        a, far = b.rng.uniform(0, 6.3), r * .85 * math.sqrt(b.rng.random())
        x, z = round(math.cos(a) * far), round(math.sin(a) * far)
        y = max((p for p in range(0, 12) if (x, p, z) in b.cells), default=0)
        c = b.rng.choice(CORALS)
        block = c + "_coral_block"
        shape = b.rng.choice(("ball", "tree", "table", "tube"))
        if shape == "ball":
            q = b.rng.uniform(1, 2.1)
            blob(b, x, y + 1, z, q, q * .8, q, block)
        elif shape == "table":
            b.fill(x, y, z, x, y + 3, z, block), b.disc(x, z, b.rng.uniform(1.5, 2.6), y + 4, y + 4, block)
        elif shape == "tube":
            for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
                b.fill(x + dx, y, z + dz, x + dx, y + b.rng.randint(2, 6), z + dz, block)
        else:
            b.fill(x, y, z, x, y + 3, z, block)
            for dx, _, dz in B.SIDES.values():
                k = b.rng.randint(1, 3)
                b.set(x + dx, y + k, z + dz, block), b.set(x + 2 * dx, y + k + 1, z + 2 * dz, block), b.set(x + 2 * dx, y + k + 2, z + 2 * dz, block)
    for (x, y, z), s in list(b.cells.items()):
        if (x, y + 1, z) not in b.cells and B.is_full(s.name) and b.chance(.4):
            c = b.rng.choice(CORALS)
            b.set(x, y + 1, z, sign(c + b.rng.choice(("_coral", "_coral_fan")), waterlogged=True) if b.chance(.7) else
                  sign("sea_pickle", pickles=b.rng.randint(1, 4), waterlogged=True))
    seabed(b, 1, .3)

