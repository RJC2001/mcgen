"""Everything that carries people: on wheels, on rails, in the air and on water.  All of them look south."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import surroundings
from .places import LAND
from .shapes import line, sign

ROADS = tuple(k for k in LAND if k not in ("swamp", "mangrove", "mushroom", "pale_garden"))
DYES = ("red", "blue", "light_blue", "yellow", "lime", "orange", "white", "black", "green", "cyan", "purple", "gray")


def paint(b: Build) -> tuple[str, str]:
    """The colour of the body and that of its stripe."""
    a = b.rng.choice(DYES)
    return a, b.rng.choice([c for c in ("white", "black", "gray", "yellow", "red") if c != a])


def road(b: Build, w: int, z0: int, z1: int, what: str = "") -> None:
    """A piece of road under the wheels, with a dashed line beside."""
    top = what or b.rng.choice(("gray_concrete", "black_concrete", "cyan_terracotta"))
    for x in range(-w - 2, w + 4):
        for z in range(z0 - 1, z1 + 2):
            b.set(x, 0, z, "smooth_stone" if x in (-w - 2, w + 3) else "white_concrete" if x == w + 2 and z % 4 < 2 and not what else top)


def wheel(b: Build, x: int, z: int, r: int, s: int, hub: str = "light_gray_concrete", tyre: str = "black_concrete") -> None:
    """A round wheel in the plane ``x``."""
    for dy in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if math.hypot(dy, dz) <= r + .35:
                b.set(x, r + 1 + dy, z + dz, hub if math.hypot(dy, dz) < r * .45 else tyre)


def lights(b: Build, w: int, y: int, z0: int, z1: int, beam: str = "pearlescent_froglight[axis=y]") -> None:
    for s in (-1, 1):
        b.set(s * w, y, z1, beam), b.set(s * w, y, z0, "redstone_block")


def seat(b: Build, x: int, y: int, z: int, wood: str = "dark_oak", way: str = "north") -> None:
    b.set(x, y, z, b.stair(wood, way))


def flags(b: Build, z1: int) -> None:
    b.entry = None
    surroundings(b, 2)


def car(b: Build, body: str, stripe: str = "", n: int = 0, w: int = 2, r: int = 1, low: int = 1, cabin: tuple = (.25, .72), high: int = 3, glass: str = "light_blue_stained_glass",
        roof: str = "", hood: int = 1, rows: int = 0, what: str = "") -> dict:
    """A body on four wheels: a hood, a cabin with seats and a boot.  Tells where its parts are."""
    n = n or b.pick(9, 12, 16)
    y0 = r + low                           # the floor
    c0, c1 = round(n * cabin[0]), round(n * cabin[1])
    top = y0 + hood + high
    road(b, w, 0, n, what)
    b.fill(-w, y0, 0, w, y0 + hood, n, body), b.fill(-w + 1, y0 + 1, c0 + 1, w - 1, y0 + hood, c1 - 1, "air")
    b.fill(-w, y0 + hood + 1, c0, w, top - 1, c1, glass)
    for z in range(c0, c1 + 1):
        for x in (-w, w):
            if z in (c0, c1) or (z - c0) % 4 == 3 and c1 - z > 1:
                b.fill(x, y0 + hood + 1, z, x, top - 1, z, body)
    b.fill(-w, top, c0, w, top, c1, roof or body), b.fill(-w + 1, y0 + 1, c0 + 1, w - 1, top - 1, c1 - 1, "air")
    b.fill(-w + 1, y0, c0 + 1, w - 1, y0, c1 - 1, "gray_wool")
    if stripe:
        for x in (-w, w):
            b.fill(x, y0 + hood, 0, x, y0 + hood, n, stripe)
    for z in (r + 1, n - r - 1):
        for s in (-1, 1):
            wheel(b, s * w, z, r, s) if w > 1 else None
    lights(b, w, y0 + hood, 0, n), b.fill(-w + 1, y0 + (hood > 1), n, w - 1, y0 + max(0, hood - 1), n, "iron_bars" if hood > 1 else body)
    b.set(-w + 1, y0 + hood + (hood == 1), c1 - 1, "lever[face=wall,facing=north,powered=false]") if B.is_full(b.get(-w + 1, y0 + hood + (hood == 1), c1).name) else None
    for i in range(rows or max(1, (c1 - c0 - 1) // 3)):
        z = c1 - 3 - i * 3
        if z > c0:
            for x in range(-w + 1, w):
                if w < 3 or x:
                    seat(b, x, y0 + 1, z)
    z = c1 - 2                             # a door on the left and on the right
    for s in (-1, 1):
        b.fill(s * w, y0 + 1, z, s * w, y0 + 2, z, "air")
        for half, dy in (("lower", 0), ("upper", 1)):
            b.set(s * w, y0 + 1 + dy, z, sign("iron_door", facing="east" if s < 0 else "west", half=half, hinge="left", open=True))
        for y in range(1, y0 + 1):
            b.set(s * (w + 1), y, z, "smooth_quartz_slab[type=%s]" % ("top" if y == y0 else "bottom")) if y == y0 or y == 1 else None
    return {"n": n, "y0": y0, "c0": c0, "c1": c1, "top": top, "w": w, "deck": y0 + hood + 1}


# ---------------------------------------------------------------------------
# on the road
# ---------------------------------------------------------------------------
@kind("car", ROADS)
def car_(b: Build) -> None:
    """A saloon, an estate, a cabriolet or a small city car."""
    a, stripe = paint(b)
    what = b.rng.choice(("saloon", "estate", "cabriolet", "city"))
    m = car(b, a + "_concrete", cabin={"saloon": (.22, .7), "estate": (.04, .7), "cabriolet": (.2, .72), "city": (.08, .84)}[what], n=b.pick(8, 10, 13) if what == "city" else 0,
            high=b.pick(2, 3, 3), w=b.pick(2, 2, 3))
    w = m["w"]
    if what == "cabriolet":                # no roof
        b.fill(-w, m["deck"], m["c0"], w, m["top"], m["c1"] - 1, "air"), b.fill(-w, m["top"], m["c1"], w, m["top"], m["c1"], "air")
        for s in (-1, 1):
            b.fill(s * w, m["y0"] + 1, m["c1"] - 2, s * w, m["y0"] + 2, m["c1"] - 2, "air")
            b.set(s * w, m["y0"] + 1, m["c1"] - 2, a + "_concrete") if b.pick(0, 0, 1) else None
        b.fill(-w + 1, m["deck"], m["c0"] - 1, w - 1, m["deck"], m["c0"] - 1, stripe + "_wool")
    elif what == "estate":
        for z in range(m["c0"] + 1, m["c1"]):
            b.set(-w + 1, m["top"] + 1, z, "iron_bars"), b.set(w - 1, m["top"] + 1, z, "iron_bars")
        b.barrel(0, m["top"] + 1, m["c0"] + 2, "north", "village/village_plains_house"), b.set(0, m["top"] + 1, m["c0"] + 3, "brown_wool")
    b.chest(0, m["y0"] + 1, m["c0"] + 1, "south", "village/village_plains_house")
    flags(b, m["n"])


@kind("taxi", ROADS)
def taxi(b: Build) -> None:
    """A cab with chequered sides: yellow, black or white."""
    a, c = b.rng.choice((("yellow", "black"), ("black", "yellow"), ("white", "orange")))
    m = car(b, a + "_concrete", high=b.pick(2, 3, 3), w=b.pick(2, 2, 3))
    for z in range(0, m["n"] + 1):
        for x in (-m["w"], m["w"]):
            if b.get(x, m["y0"] + 1, z).name == a + "_concrete" and z % 2:
                b.set(x, m["y0"] + 1, z, c + "_concrete")
    z = (m["c0"] + m["c1"]) // 2
    b.fill(-1, m["top"] + 1, z, 1, m["top"] + 1, z, "ochre_froglight[axis=x]" if a != "yellow" else "pearlescent_froglight[axis=x]")
    flags(b, m["n"])


@kind("police_car", ROADS)
def police_car(b: Build) -> None:
    """Blue and red lamps on the roof flash when the lever is moved."""
    a, c = b.rng.choice((("white", "blue"), ("black", "white"), ("blue", "white")))
    m = car(b, a + "_concrete", c + "_concrete", high=b.pick(2, 3, 3), w=b.pick(2, 2, 3))
    z = (m["c0"] + m["c1"]) // 2
    y = m["top"] + 1
    for x, dye in ((-m["w"] + 1, "blue"), (m["w"] - 1, "red")):
        b.set(x, y, z, "sea_lantern" if dye == "blue" else "redstone_block"), b.set(x, y + 1, z, dye + "_stained_glass")
    b.set(0, y, z, "gray_concrete"), b.set(0, y, z + 1, "bell[attachment=floor,facing=south]")
    b.fill(-m["w"] + 1, m["y0"] + 1, m["c0"] + 2, m["w"] - 1, m["y0"] + 2, m["c0"] + 2, "iron_bars") if b.size == "large" else None
    flags(b, m["n"])


@kind("ambulance", ROADS)
def ambulance(b: Build) -> None:
    """A van with a bed and medicines."""
    m = car(b, "white_concrete", b.rng.choice(("red", "orange", "yellow")) + "_concrete", cabin=(.04, .84), high=4, w=b.pick(2, 3, 3), n=b.pick(10, 13, 17), glass="white_concrete")
    w, y, n = m["w"], m["y0"], m["n"]
    k = m["c1"] - 4
    for s in (-1, 1):                      # windows only in front
        b.fill(s * w, y + 3, k, s * w, y + 3, m["c1"] - 1, "light_blue_stained_glass")
        zc = (m["c0"] + k) // 2
        b.set(s * w, y + 3, zc, "red_concrete")
        for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b.set(s * w, y + 3 + dy, zc + dz, "red_concrete")
    b.fill(-w + 1, y + 3, m["c1"], w - 1, m["top"] - 1, m["c1"], "light_blue_stained_glass")
    b.fill(-w + 1, m["top"] + 1, m["c1"] - 2, w - 1, m["top"] + 1, m["c1"] - 2, "sea_lantern"), b.fill(-w + 1, m["top"] + 2, m["c1"] - 2, w - 1, m["top"] + 2, m["c1"] - 2, "blue_stained_glass")
    b.fill(-w + 1, y + 1, m["c0"] + 1, w - 1, y + 1, k, "air")
    b.bed(-w + 1, y + 1, m["c0"] + 3, "north", "white"), b.set(w - 1, y + 1, m["c0"] + 1, "brewing_stand"), b.barrel(w - 1, y + 1, m["c0"] + 2, "up", "village/village_temple"), b.set(w - 1, m["top"] - 1, m["c0"] + 2, "lantern[hanging=true]")
    b.fill(0, y + 1, m["c0"], 0, y + 2, m["c0"], "air")
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(0, y + 1 + dy, m["c0"], sign("iron_door", facing="south", half=half, hinge="left", open=True))
    flags(b, n)


@kind("fire_engine", ROADS)
def fire_engine(b: Build) -> None:
    """A red engine with a ladder one can climb and dispensers of water."""
    n, w = b.pick(13, 18, 24), b.pick(2, 3, 3)
    m = car(b, "red_concrete", "white_concrete", cabin=(.72, .97), high=3, w=w, n=n, hood=2, rows=1)
    y, z1 = m["deck"], m["c0"] - 1
    b.fill(-w, y, 0, w, y + 1, z1, "red_concrete"), b.fill(-w + 1, y, 1, w - 1, y + 1, z1 - 1, "light_blue_concrete")
    for s in (-1, 1):                      # lockers with hoses
        for z in range(2, z1 - 1, 3):
            b.set(s * w, y, z, "iron_block"), b.set(s * w, y, z + 1, "iron_block")
        b.set(s * w, y - 1, z1 - 1, "dispenser[facing=%s,triggered=false]" % ("west" if s < 0 else "east"))
        if b.loot:
            from .works import _byte
            b.data[s * w, y - 1, z1 - 1] = {"id": "minecraft:dispenser", "Items": [{"Slot": _byte(0), "id": "minecraft:water_bucket", "count": 1}]}
        b.set(s * (w + 1), y - 1, z1 - 2, "air"), b.set(s * (w + 1), y - 1, z1 - 1, "air")
        b.set(s * w, y, z1 - 1, "red_concrete"), b.set(s * (w + 1), y, z1 - 1, "lever[face=wall,facing=%s,powered=false]" % ("west" if s < 0 else "east"))
    b.fill(-1, y + 2, 1, 1, y + 2, 3, "gray_concrete")
    h = b.pick(5, 9, 14)                   # the ladder rises over the cab
    for i in range(h):
        z, yy = 2 + round(i * .75), y + 3 + i
        if yy > 28:
            break
        b.set(-1, yy, z, "iron_block"), b.set(1, yy, z, "iron_block"), b.set(0, yy, z, "smooth_quartz_stairs[facing=south,half=bottom]")
        b.set(-1, yy, z + 1, "light_gray_concrete"), b.set(1, yy, z + 1, "light_gray_concrete"), b.set(0, yy, z + 1, "light_gray_concrete", keep=True)
    for x in (-w + 1, w - 1):
        b.set(x, m["top"] + 1, n - 2, "sea_lantern"), b.set(x, m["top"] + 2, n - 2, "blue_stained_glass")
    b.set(0, m["top"] + 1, n - 2, "bell[attachment=floor,facing=south]")
    flags(b, n)


@kind("camper", ROADS)
def camper(b: Build) -> None:
    """A van to live in, with an awning, a table and a fire beside it."""
    a = b.rng.choice(("light_blue", "orange", "lime", "yellow", "red", "cyan"))
    w, n = b.pick(2, 3, 3), b.pick(11, 14, 19)
    m = car(b, a + "_concrete", "", cabin=(.04, .94), high=3, w=w, n=n, hood=1, rows=1, glass="white_concrete", roof="white_concrete")
    y, c0, c1 = m["y0"], m["c0"], m["c1"]
    for s in (-1, 1):
        for z in range(c0 + 2, c1 - 1):
            if (z - c0) % 4 not in (0,) and z != c1 - 2:
                b.set(s * w, y + 3, z, "glass_pane")
    b.fill(-w + 1, y + 3, c1, w - 1, y + 3, c1, "light_blue_stained_glass")
    b.fill(-w + 1, y + 1, c0 + 1, w - 1, y + 1, c1 - 4, "air")
    b.bed(-w + 1, y + 1, c0 + 2, "north", a), b.bed(w - 1, y + 1, c0 + 2, "north", a), b.set(-w + 1, y + 1, c0 + 4, "smoker[facing=east,lit=false]"), b.chest(-w + 1, y + 1, c0 + 5, "east", "village/village_plains_house")
    b.set(w - 1, y + 1, c0 + 4, "crafting_table"), b.set(0, m["top"] - 1, c0 + 3, "lantern[hanging=true]"), b.set(0, y + 1, c0 + 1, "bookshelf")
    for i in range(3):                     # the awning
        for z in range(c0 + 2, c1 - 3):
            b.set(w + 1 + i, m["top"] - (i == 2), z, (a if z % 2 else "white") + "_wool")
    for z in (c0 + 2, c1 - 4):
        b.fill(w + 3, 1, z, w + 3, m["top"] - 2, z, "birch_fence")
    b.set(w + 2, 1, c0 + 4, "birch_fence"), b.set(w + 2, 2, c0 + 4, "white_carpet"), b.set(w + 2, 1, c0 + 3, "birch_stairs[facing=north,half=bottom]"), b.set(w + 2, 1, c0 + 5, "birch_stairs[facing=south,half=bottom]")
    b.set(w + 5, 0, c0 + 4, "campfire[lit=true]"), b.set(w + 4, 0, c0 + 4, B.full(b.style.base)), b.set(w + 6, 0, c0 + 4, B.full(b.style.base))
    b.set(0, m["top"] + 1, c0 + 4, "daylight_detector[inverted=false,power=0]"), b.set(1, m["top"] + 1, c0 + 4, "daylight_detector[inverted=false,power=0]")
    flags(b, n)


@kind("bus", ROADS)
def bus(b: Build) -> None:
    """A coach, a school bus or a double-decker, with a stop."""
    what = b.rng.choice(("city", "school", "double") if b.size != "small" else ("city", "school"))
    a = {"school": "yellow", "double": "red"}.get(what) or b.rng.choice(("light_blue", "green", "orange", "blue"))
    n, w = b.pick(15, 20, 27), b.pick(2, 3, 3)
    m = car(b, a + "_concrete", "black_concrete" if what == "school" else "white_concrete", cabin=(.0, .86 if what == "school" else 1), high=3, w=w, n=n, hood=1)
    lights(b, w, m["y0"] + 1, 0, n)
    if what == "double":
        y = m["top"]
        b.ring(-w, 0, w, n, y + 1, y + 3, "light_blue_stained_glass"), b.ring(-w, 0, w, n, y + 1, y + 1, "red_concrete"), b.fill(-w, y + 4, 0, w, y + 4, n, "white_concrete"), b.fill(-w + 1, y + 1, 1, w - 1, y + 3, n - 1, "air")
        for z in range(3, n - 1, 3):
            for x in range(-w + 1, w):
                if x:
                    seat(b, x, y + 1, z)
        for z in range(0, n + 1, 4):
            for x in (-w, w):
                b.fill(x, y + 1, z, x, y + 3, z, "red_concrete")
        for yy in range(m["y0"] + 1, y + 1):
            b.set(0, yy, 1, "ladder[facing=south]")
        b.set(0, y + 1, 1, "air"), b.fill(0, m["y0"] + 1, 0, 0, y, 0, "red_concrete")
    x = w + 3                              # the stop
    b.fill(x, 1, n - 3, x, 3, n - 3, "iron_bars"), b.set(x, 4, n - 3, "yellow_concrete"), b.set(x, 1, n - 6, b.stair(b.style.floor, "east")), b.set(x, 1, n - 5, b.stair(b.style.floor, "east"))
    flags(b, n)


@kind("truck", ROADS)
def truck(b: Build) -> None:
    """A lorry with a container, a tank or logs."""
    a, stripe = paint(b)
    what = b.rng.choice(("box", "tank", "logs", "hay"))
    n, w = b.pick(14, 19, 27), b.pick(2, 3, 3)
    m = car(b, a + "_concrete", "", cabin=(.78 if b.size != "small" else .7, .98), high=3, w=w, n=n, hood=2, rows=1)
    k, y = m["c0"] - 2, m["y0"]
    b.fill(-w, y, 0, w, y + 2, m["c0"] - 1, "air"), b.fill(-w, y, 0, w, y, m["c0"] - 1, "gray_concrete"), b.fill(-w + 1, y + 1, k + 1, w - 1, y + 1, k + 1, "polished_deepslate")
    for s in (-1, 1):
        wheel(b, s * w, 2, 1, s), wheel(b, s * w, 6, 1, s) if n > 16 else None
        b.set(s * w, y, 0, "redstone_block")
        b.fill(s * w, m["y0"] + 1, m["c0"], s * w, m["top"] + 2, m["c0"], "iron_block") if s > 0 else None
    if what == "box":
        c = stripe if stripe != a else "white"
        b.fill(-w, y + 1, 0, w, y + 5, k, c + "_concrete"), b.fill(-w + 1, y + 1, 1, w - 1, y + 4, k - 1, "air")
        for s in (-1, 1):
            for z in range(2, k - 1):
                b.set(s * w, y + 3, z, a + "_concrete")
        b.fill(0, y + 1, 0, 0, y + 2, 0, "air")
        for i in range(b.pick(2, 4, 7)):
            x, z = b.rng.choice((-w + 1, w - 1)), b.rng.randint(2, k - 2)
            b.barrel(x, y + 1, z, "up", "village/village_weaponsmith") if i < 3 else b.set(x, y + 1, z, "barrel[facing=up]")
    elif what == "tank":
        for z in range(0, k + 1):
            for x in range(-w, w + 1):
                for yy in range(0, 2 * w + 1):
                    d = math.hypot(x, yy - w)
                    if d <= w + .3:
                        b.set(x, y + 1 + yy, z, "light_gray_concrete" if z % 5 else stripe + "_concrete") if d > w - 1 or z in (0, k) else b.set(x, y + 1 + yy, z, "air")
        b.set(0, y + 2 * w + 2, k // 2, "iron_trapdoor[facing=south,half=bottom,open=false]")
    else:
        for x in (-w, w):
            for z in range(1, k, 3):
                b.fill(x, y + 1, z, x, y + 3, z, "iron_bars")
        for x in range(-w + 1, w):
            for i in range(3 if w > 2 else 2):
                if abs(x) + i <= w:
                    b.fill(x, y + 1 + i, 1, x, y + 1 + i, k - 1, "hay_block[axis=x]" if what == "hay" else B.log(b.style.tree[0] if b.style.tree[0] in B.WOODS else "oak") + "[axis=z]")
    flags(b, n)


@kind("monster_truck", ROADS)
def monster_truck(b: Build) -> None:
    """A pick-up on wheels taller than a man, on top of crushed cars."""
    a, stripe = paint(b)
    r = b.pick(1, 2, 3)
    w, n = b.pick(2, 3, 3), b.pick(9, 13, 17)
    m = car(b, a + "_concrete", stripe + "_concrete", cabin=(.4, .74), high=3, w=w, n=n, r=r, low=r + 1, rows=1, what="coarse_dirt")
    for z in (r + 1, n - r - 1):           # the wheels stand outside
        for s in (-1, 1):
            wheel(b, s * w, z, r, s, a + "_concrete")
            wheel(b, s * (w + 1), z, r, s, "light_gray_concrete"), b.fill(s, r + 1, z, s * w, r + 1, z, "polished_deepslate")
        b.fill(0, r + 1, z, 0, m["y0"] - 1, z, "iron_bars")
    b.fill(-w + 1, m["deck"] - 1, 1, w - 1, m["deck"] - 1, m["c0"] - 1, "air"), b.fill(-w + 1, m["y0"], 1, w - 1, m["y0"], m["c0"] - 1, "gray_concrete")
    for x in range(-w + 1, w):             # flames and lamps
        b.set(x, m["top"] + 1, m["c1"] - 1, "pearlescent_froglight[axis=y]")
        b.set(x, m["deck"] - 1, n - 1, b.rng.choice((stripe, "orange")) + "_concrete")
    for s in (-1, 1):
        z = m["c1"] - 2
        for y in range(1, m["y0"] + 1):
            b.set(s * (w + 1), y, z, "ladder[facing=%s]" % ("west" if s < 0 else "east")) if b.empty(s * (w + 1), y, z) or "slab" in b.get(s * (w + 1), y, z).name else None
            b.set(s * w, y, z, "gray_concrete", keep=True)
    flags(b, n)


@kind("race_car", ROADS)
def race_car(b: Build) -> None:
    """A low racing car with wings on a grid with a chequered line."""
    a, stripe = paint(b)
    n, w = b.pick(11, 15, 21), b.pick(2, 3, 4)
    road(b, w + 1, -1, n + 2)
    for x in range(-w - 2, w + 3):
        for z in (n + 1, n + 2):
            b.set(x, 0, z, "white_concrete" if (x + z) % 2 else "black_concrete")
    body, r = a + "_concrete", b.pick(1, 1, 2)
    y = r + 1
    for z in range(0, n + 1):
        q = 0 if z > n * .75 else 1 if z > n * .2 or w < 4 else 2
        b.fill(-q, y, z, q, y, z, body)
        if n * .12 < z < n * .5:
            b.fill(-q - 1, y, z, q + 1, y, z, body), b.fill(-(q + 1), y, z, -(q + 1), y, z, stripe + "_concrete"), b.fill(q + 1, y, z, q + 1, y, z, stripe + "_concrete")
        if z < n * .38:
            b.fill(0, y + 1, z, 0, y + 1 + (z > n * .15), z, body)
    s0 = round(n * .5)
    b.set(0, y, s0, "air"), b.set(0, y - 1, s0, "black_concrete"), b.set(0, y, s0, "black_concrete"), seat(b, 0, y + 1, s0), b.set(0, y + 1, s0 + 1, "lever[face=floor,facing=north,powered=false]")
    b.fill(-w, y, n, w, y, n, stripe + "_concrete"), b.fill(-w, y, n, -w, y + 1, n, body), b.fill(w, y, n, w, y + 1, n, body)         # wings
    b.fill(-w + 1, y + 1, 0, -w + 1, y + 3, 0, body), b.fill(w - 1, y + 1, 0, w - 1, y + 3, 0, body), b.fill(-w, y + 3, 0, w, y + 3, 0, stripe + "_concrete"), b.fill(-w + 1, y, 0, w - 1, y, 0, body)
    for z in (r + 1, n - r - 2):
        b.fill(-w, r + 1, z, w, r + 1, z, "polished_deepslate", keep=True)
        for s in (-1, 1):
            wheel(b, s * w, z, r, s, "yellow_concrete"), wheel(b, s * (w - 1), z, r, s, "black_concrete") if w > 3 else None
    b.set(0, y, s0, "black_concrete")
    x = w + 4                              # lights at the start
    b.fill(x, 0, n, x, 5, n, "iron_bars"), b.set(x, 0, n, "smooth_stone")
    for i, c in enumerate(("lime", "yellow", "red")):
        b.set(x, 6 + i, n, "black_concrete"), b.set(x, 6 + i, n - 1, "redstone_lamp[lit=false]"), b.set(x, 6 + i, n - 2, sign("lever", face="wall", facing="north", powered=False))
        b.set(x, 6 + i, n + 1, c + "_concrete")
    flags(b, n)


@kind("motorcycle", ROADS)
def motorcycle(b: Build) -> None:
    """A motorbike, now and then with a sidecar."""
    a, stripe = paint(b)
    k = b.pick(2, 3, 4)
    n = 5 * k
    road(b, 3, -k, n + k)
    for z in (0, n - k // 2):
        for dy in range(-k, k + 1):
            for dz in range(-k, k + 1):
                d = math.hypot(dy, dz)
                if k - .8 < d <= k + .35:
                    b.set(0, k + 1 + dy, z + dz, "black_concrete")
                elif d <= k and (dy == 0 or dz == 0):
                    b.set(0, k + 1 + dy, z + dz, "iron_bars" if d else "light_gray_concrete")
        b.set(0, k + 1, z, "iron_block")
    line(b, (0, k + 1, 0), (0, k + 2, n // 2), "polished_deepslate"), b.fill(0, k, k + 1, 0, k + 1, n // 2 + 1, "light_gray_concrete"), b.fill(-(k > 2), k + 1, k + 2, (k > 2), k + 2, n // 2, "iron_block")
    line(b, (0, k + 1, n - k // 2), (0, 2 * k + 3, n - k - 1), "light_gray_concrete")
    y = 2 * k + 1                          # the tank, the saddle, the handlebars
    b.fill(-(k > 2), y, n // 2, (k > 2), y + (k > 2), n - k - 2, a + "_concrete"), b.set(0, y + 1, n // 2 + 1, stripe + "_concrete")
    for z in range(1, n // 2):
        b.set(0, y, z, "black_wool")
        b.set(0, y - 1, z, a + "_concrete")
    b.fill(-2, 2 * k + 3, n - k - 1, 2, 2 * k + 3, n - k - 1, "gray_concrete"), b.set(0, 2 * k + 2, n - k, "pearlescent_froglight[axis=z]"), b.set(0, y - 1, 0, "redstone_block")
    b.fill(0, y - 1, 0, 0, y, 1, a + "_concrete"), b.set(0, y - 1, -1, "redstone_block")
    b.fill(1, k, 0, 1, k, n // 2, "light_gray_concrete")
    b.fill(1, 1, n // 2, 1, k - 1, n // 2, "iron_bars")
    if b.chance(.4) or b.size == "small":
        x0 = 3
        b.fill(x0, 2, k, x0 + 2, 2, n - k, a + "_concrete"), b.ring(x0, k, x0 + 2, n - k, 3, 3, a + "_concrete"), seat(b, x0 + 1, 3, k + 1), b.fill(x0 + 1, 3, n - k + 1, x0 + 1, 3, n - k + 1, a + "_concrete")
        b.fill(2, 2, n // 2, 2, 2, n // 2, "gray_concrete"), b.set(1, 2, n // 2, "gray_concrete"), b.fill(x0 + 3, 1, n // 2 - 1, x0 + 3, 2, n // 2 + 1, "black_concrete"), b.fill(x0 + 3, 3, n // 2, x0 + 3, 3, n // 2, "black_concrete")
    flags(b, n)


@kind("bicycle", ROADS)
def bicycle(b: Build) -> None:
    """A bicycle, a penny-farthing or a tandem."""
    a, _ = paint(b)
    k = b.pick(2, 3, 4)
    what = b.rng.choice(("bicycle", "penny", "tandem"))
    tube = a + "_concrete"

    def ring_(z, r, y):
        for i in range(48):
            t = i * 6.283 / 48
            b.set(0, y + round(math.sin(t) * r), z + round(math.cos(t) * r), "black_concrete")
        for dy, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            for i in range(1, r):
                b.set(0, y + dy * i, z + dz * i, "iron_bars")
        b.set(0, y, z, "light_gray_concrete")
    if what == "penny":
        r, s = k * 2, k
        n = r + s + 2
        road(b, 2, -s, n + r)
        ring_(n, r, r + 1), ring_(0, s, s + 1)
        top = 2 * r + 2
        line(b, (0, r + 1, n), (0, top + 1, n - 1), tube)
        for i in range(12):                # the backbone follows the great wheel
            t = i / 11 * 1.35
            line(b, (0, r + 1 + math.cos(t) * (r + 1), n - math.sin(t) * (r + 1.4)), (0, r + 1 + math.cos(t) * (r + 1), n - math.sin(t) * (r + 1.4)), tube)
        line(b, (0, s + 1, 0), (0, r + 1, n - r - 1), tube)
        b.set(0, top + 1, n - 3, "brown_wool"), b.set(0, top, n - 3, tube), b.fill(-1, top + 2, n - 1, 1, top + 2, n - 1, "gray_concrete"), b.set(0, top + 1, n - 1, tube)
        b.fill(1, r + 1, n, 1, r + 1, n, "gray_concrete")
    else:
        more = k * 2 + 1 if what == "tandem" else 0
        n = k * 4 + 1 + more
        road(b, 2, -k, n + k)
        ring_(0, k, k + 1), ring_(n, k, k + 1)
        y1 = 2 * k + 3
        line(b, (0, k + 1, 0), (0, k + 1, n // 2), tube), line(b, (0, k + 1, 0), (0, y1, k + 1), tube), line(b, (0, k + 1, n // 2), (0, y1, k + 1), tube)
        line(b, (0, y1, k + 1), (0, y1, n - k), tube), line(b, (0, k + 1, n // 2), (0, y1, n - k), tube), line(b, (0, k + 1, n), (0, y1 + 1, n - k), tube)
        for z in [k + 1] + ([k + 1 + more] if more else []):
            b.set(0, y1 + 1, z, "gray_concrete"), b.set(0, y1 + 2, z, "brown_wool"), b.set(0, y1 + 2, z - 1, "brown_wool")
        for z in [n - k] + ([n - k - more] if more else []):
            b.set(0, y1 + 1, z, tube), b.fill(-2, y1 + 2, z, 2, y1 + 2, z, "gray_concrete")
        b.set(0, y1 + 1, n - k + 1, "ochre_froglight[axis=z]"), b.set(0, 2 * k + 2, -1, "redstone_block"), b.set(1, k + 1, n // 2, "gray_concrete"), b.set(-1, k, n // 2, "gray_concrete")
        if b.chance(.5):
            b.set(0, 2 * k + 2, 0, tube), b.set(0, 2 * k + 3, 0, "barrel[facing=up]")
    b.fill(1, 1, b.pick(3, 4, 6), 1, k, b.pick(3, 4, 6), "iron_bars")
    flags(b, 0)


# ---------------------------------------------------------------------------
# that work
# ---------------------------------------------------------------------------
@kind("tractor", ("plains", "forest", "birch_forest", "savanna", "taiga", "cherry", "badlands", "jungle", "mountains"))
def tractor(b: Build) -> None:
    """A tractor with a plough, a trailer or a harrow on a strip of field."""
    a = b.rng.choice(("green", "red", "blue", "orange"))
    R, r, w, n = b.pick(2, 3, 4), b.pick(1, 1, 2), b.pick(2, 3, 4), b.pick(9, 13, 17)
    body, hub = a + "_concrete", "yellow_concrete"
    back = b.pick(5, 7, 9)
    for x in range(-w - 2, w + 3):
        for z in range(-back, n + 2):
            wet = x % 3 == 0
            b.set(x, 0, z, "farmland[moisture=7]" if z < 0 and not wet else "coarse_dirt")
    y = r + 2
    b.fill(-1, y, R, 1, y + 1, n, body), b.fill(-1, y + 2, n // 2 + 1, 1, y + 2 + (R > 2), n, body), b.fill(-1, y, n, 1, y + 1, n, "iron_bars"), b.fill(-1, y - 1, R, 1, y - 1, n, "gray_concrete")
    for s in (-1, 1):
        b.set(s, y + 2, n, "pearlescent_froglight[axis=z]")
        for i in range(1 if w < 4 else 2):
            wheel(b, s * (w - i), R, R, s, hub)
        wheel(b, s * (w - 1), n - r - 1, r, s, hub)
        b.fill(s * 2, R * 2 + 2, 0, s * (w), R * 2 + 2, 2 * R, body)             # mudguards
    b.fill(-w, R + 1, R, w, R + 1, R, "polished_deepslate", keep=True), b.fill(-w + 1, r + 1, n - r - 1, w - 1, r + 1, n - r - 1, "polished_deepslate", keep=True)
    c0, c1, f = 1, n // 2, 2 * R + 2       # the cab
    b.fill(-1, y, c0, 1, f, c1, body), b.fill(-2, f, c0, 2, f, c1, body), b.fill(-2, f + 1, c0, 2, f + 3, c1, "light_blue_stained_glass"), b.fill(-1, f + 1, c0 + 1, 1, f + 3, c1 - 1, "air")
    for x in (-2, 2):
        for z in (c0, c1):
            b.fill(x, f + 1, z, x, f + 3, z, "black_concrete")
    b.fill(-2, f + 4, c0, 2, f + 4, c1, body), seat(b, 0, f + 1, c0 + 1), b.set(0, f + 1, c1 - 1, "lever[face=floor,facing=north,powered=false]") if c1 - c0 > 3 else None
    b.fill(2, f + 1, c0 + 1, 2, f + 2, c0 + 1, "air"), b.set(1, y + 3 + (R > 2), n - 2, "polished_deepslate"), b.fill(1, y + 4, n - 2, 1, y + 5, n - 2, "gray_concrete") if R < 3 else b.fill(1, y + 4, n - 2, 1, y + 6, n - 2, "gray_concrete")
    what = b.rng.choice(("plough", "trailer"))
    b.fill(0, r + 1, -2, 0, r + 1, 0, "polished_deepslate")
    if what == "plough":
        for i, x in enumerate(range(-w + 1, w, 2)):
            z = -3 - i % 3
            b.fill(x, 2, z, x, 3, z, "iron_block"), b.set(x, 1, z, "polished_deepslate"), b.set(x, 3, z + 1, "gray_concrete") if z < -3 else None
        b.fill(-w + 1, 3, -3, w - 1, 3, -3, "gray_concrete"), b.fill(0, 2, -2, 0, 3, -2, "gray_concrete")
    else:
        q = min(w - 1, 3)
        b.fill(-q, 2, -back, q, 2, -2, "spruce_planks"), b.ring(-q, -back, q, -2, 3, 3, "spruce_fence")
        for s in (-1, 1):
            wheel(b, s * (q + 1), -back // 2 - 1, 1, s, hub)
        b.fill(-q + 1, 3, -back + 1, q - 1, 3 + (R > 2), -3, "hay_block[axis=x]"), b.set(0, r + 1, -2, "spruce_planks")
    flags(b, n)


@kind("excavator", ROADS)
def excavator(b: Build) -> None:
    """A digger on tracks with a raised arm over a heap of earth."""
    k = b.pick(.7, 1, 1.35)
    S = lambda v: round(v * k)  # noqa: E731
    w, n = S(4), S(10)
    a = b.rng.choice(("yellow", "orange", "yellow", "lime"))
    b.fill(-w - 1, 0, -1, w + 1, 0, n + 1, "coarse_dirt")
    for s in (-1, 1):                      # tracks
        x0, x1 = sorted((s * w, s * (w - max(1, S(1.4)))))
        for x in range(x0, x1 + 1):
            for z in range(0, n + 1):
                for y in range(1, S(3) + 1):
                    if not (z in (0, n) and y in (1, S(3))):
                        b.set(x, y, z, "black_concrete" if y in (1, S(3)) or z in (0, n) else "light_gray_concrete" if z % 2 else "gray_concrete")
    f = S(3) + 1
    b.fill(-w + 1, S(2), S(2), w - 1, S(2), n - S(2), "gray_concrete"), b.fill(-w + 1, f, 0, w - 1, f, n - 1, "gray_concrete")
    b.fill(-w + 1, f + 1, 0, w - 1, f + S(3), S(5), a + "_concrete"), b.fill(-w + 1, f + 1, 0, w - 1, f + S(2), 0, "gray_concrete")
    x1 = 0 if k < 1 else -1                # the cab on the left
    b.fill(-w + 1, f + 1, S(5), x1, f + 5, n - 1, "light_blue_stained_glass"), b.fill(-w + 2, f + 1, S(5) + 1, x1 - 1, f + 4, n - 2, "air") if x1 - 1 >= -w + 2 else None
    for x in (-w + 1, x1):
        for z in (S(5), n - 1):
            b.fill(x, f + 1, z, x, f + 5, z, a + "_concrete")
    b.fill(-w + 1, f + 5, S(5), x1, f + 5, n - 1, a + "_concrete"), seat(b, -w + 2, f + 1, S(5) + 1) if x1 - 1 >= -w + 2 else None
    b.fill(-w + 1, f + 1, S(5) + 2, -w + 1, f + 2, S(5) + 2, "air")
    x = w - 2                              # boom, stick and bucket
    p, q, e = (x, f + 1, n - S(3)), (x, f + S(9), n + S(4)), (x, f + S(3), n + S(9))
    arm = a + "_concrete"
    line(b, p, q, arm, .6 if k >= 1 else 0), line(b, q, e, arm, .6 if k > 1 else 0), line(b, (x, f + 2, n - 1), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 1, (p[2] + q[2]) / 2 + 1), "light_gray_concrete")
    by, bz = e[1], e[2]
    b.fill(x - 1, by - S(3), bz - 1, x + 1, by - 1, bz + 1, "gray_concrete")
    b.fill(x, by - S(3) + 1, bz - 1, x, by - 1, bz, b.style.under if b.style.under not in B.FALLING else "dirt")
    for i in range(3):
        b.set(x - 1 + i, by - S(3) - 1, bz - 1, "iron_bars")
    heap = S(3)
    for y in range(0, heap + 1):
        b.disc(x - 2, bz, heap - y, y, y, (("coarse_dirt", 3), ("dirt", 2), ("rooted_dirt", 1)), keep=True)
    flags(b, n)


@kind("dump_truck", ROADS + ("dripstone",))
def dump_truck(b: Build) -> None:
    """A tipper full of ore, with its body up or down."""
    a = b.rng.choice(("yellow", "orange", "white"))
    r, w, n = b.pick(1, 2, 3), b.pick(2, 3, 4), b.pick(11, 15, 20)
    y = 2 * r + 1
    road(b, w, 0, n, "coarse_dirt")
    b.fill(-w + 1, r + 1, 0, w - 1, y, n, "gray_concrete")
    for z in (r + 1, n - r - 1):
        for s in (-1, 1):
            wheel(b, s * w, z, r, s, a + "_concrete")
            wheel(b, s * (w - 1), z, r, s) if r > 1 else None
    c0 = n - b.pick(3, 4, 5)
    b.fill(-w, y + 1, c0, w, y + 1, n, a + "_concrete"), b.fill(-w, y + 2, c0, 0, y + 4, n - 1, "light_blue_stained_glass"), b.fill(-w, y + 5, c0, 0, y + 5, n - 1, a + "_concrete"), b.fill(-w + 1, y + 2, c0 + 1, -1, y + 4, n - 2, "air")
    for x in (-w, 0):
        for z in (c0, n - 1):
            b.fill(x, y + 2, z, x, y + 4, z, a + "_concrete")
    seat(b, -1, y + 2, c0 + 1), b.fill(1, y + 2, c0, w, y + 2, n, "iron_bars"), b.fill(-w, y + 2, c0 + 1, -w, y + 3, c0 + 1, "air")
    for s in (-1, 1):
        b.set(s * (w - 1), y, n + 1, "pearlescent_froglight[axis=z]")
    for yy in range(1, y + 2):             # up to the cab
        b.set(1, yy, n + 1, "ladder[facing=south]")
    b.fill(1, 1, n, 1, y, n, "gray_concrete"), b.set(1, y + 2, n, "air")
    up = b.chance(.45)
    ores = [("raw_iron_block", 2), ("raw_copper_block", 2), ("coal_block", 2), ("cobblestone", 4), ("raw_gold_block", .5), ("iron_ore", 1), ("diamond_ore", .2)]
    for z in range(0, c0 - 1):
        t = z / max(1, c0 - 2)
        lift = round(t * b.pick(4, 6, 9)) if up else 0
        b.fill(-w, y + 1 + lift, z, w, y + 1 + lift, z, a + "_concrete")
        for x in (-w, w):
            b.fill(x, y + 2 + lift, z, x, y + 3 + lift, z, a + "_concrete")
        if z == c0 - 2 or up and lift != round((z + 1) / max(1, c0 - 2) * b.pick(4, 6, 9)):
            b.fill(-w, y + 1 + lift, z, w, y + 2 + lift, z, a + "_concrete")
        if not up:
            for x in range(-w + 1, w):
                b.fill(x, y + 2, z, x, y + 2 + round(1.8 * math.sin(3.14 * (z + 1) / c0) * (1 - abs(x) / (w + 1))) + (0 if z else -1), z, ores)
    if up:
        b.fill(0, y + 1, c0 - 4, 0, y + round((c0 - 4) / max(1, c0 - 2) * b.pick(4, 6, 9)), c0 - 4, "iron_block")
        for yy in range(0, 3):
            b.disc(0, -2, 2 - yy, yy, yy, ores, keep=True)
    else:
        b.fill(-w, y + 2, 0, w, y + 2, 0, a + "_concrete")
    flags(b, n)


@kind("hay_cart", ("plains", "forest", "birch_forest", "savanna", "taiga", "cherry", "dark_forest", "desert", "swamp", "meadow"))
def hay_cart(b: Build) -> None:
    """A farm cart with hay, barrels or pumpkins, and its horse."""
    st = b.style
    r, w, n = b.pick(1, 2, 2), b.pick(1, 2, 2), b.pick(5, 7, 10)
    y = r + 2
    b.fill(-w, y, 0, w, y, n, B.full(st.floor))
    for x in (-w, w):
        for z in range(0, n + 1):
            b.set(x, y + 1, z, b.fence()), b.set(x, y + 2, z, b.fence()) if z % 3 == 0 else None
    for z in ([n // 2] if n < 9 else [2, n - 2]):
        b.fill(-w - 1, r + 1, z, w + 1, r + 1, z, b.post("x"))
        for s in (-1, 1):
            wheel(b, s * (w + 1), z, r, s, "spruce_planks", "stripped_dark_oak_log[axis=x]" if st.floor != "dark_oak" else "stripped_birch_log[axis=x]")
    b.fill(-w + (w > 1), y + 1, 0, w - (w > 1), y + 1, 0, "air")
    what = b.rng.choice(("hay", "barrels", "pumpkins", "wool"))
    for x in range(-w + 1, w) if w > 1 else (0,):
        for z in range(1, n):
            for i in range(1, b.rng.randint(1, 3) + 1):
                if what == "hay":
                    b.set(x, y + i, z, "hay_block[axis=x]")
                elif i == 1 or b.chance(.4) and i == 2:
                    b.set(x, y + i, z, {"barrels": "barrel[facing=up]", "pumpkins": b.rng.choice(("pumpkin", "melon")), "wool": b.rng.choice(("white", "brown", "gray", st.dye)) + "_wool"}[what])
    b.barrel(0, y + 1, 1, "up", "village/village_plains_house")
    for x in (-1, 1):                      # shafts and the horse
        b.fill(x, y - 1, n + 1, x, y - 1, n + 4, b.fence())
        b.set(x, y - 1, n, b.fence())
    b.entity(0, 1, n + 3, b.rng.choice(("horse", "donkey", "mule")), 0)
    b.fill(0, 1, n + 2, 0, 3, n + 4, "air")
    b.fill(0, 1, 0, 0, y - 1, 0, b.fence()) if n < 9 else None
    b.lamp(0, y + 1, n) if b.empty(0, y + 1, n) else None
    flags(b, n)


# ---------------------------------------------------------------------------
# on rails, in the air, on water
# ---------------------------------------------------------------------------
@kind("locomotive", ROADS)
def locomotive(b: Build) -> None:
    """A steam engine, a diesel or an express with its own piece of track."""
    what = b.rng.choice(("steam", "diesel", "express"))
    n, w, r = b.pick(12, 18, 27), b.pick(2, 2, 3), b.pick(1, 1, 2)
    a, stripe = paint(b)
    body = a + "_concrete"
    for z in range(-1, n + 3):
        b.fill(-w - 1, 0, z, w + 1, 0, z, (("cobblestone", 2), ("andesite", 1), ("stone", 1)))
        if z % 2 == 0:
            b.fill(-w - 1, 0, z, w + 1, 0, z, "spruce_planks")
    y = 2 * r + 1
    b.fill(-w + 1, r + 1, 0, w - 1, y, n, "polished_deepslate")
    for z in range(r + 1, n - r + 1, 2 * r + 2):
        for s in (-1, 1):
            wheel(b, s * (w - 1), z, r, s, "red_concrete" if what == "steam" else "light_gray_concrete", "polished_deepslate")
    b.fill(-w, y + 1, 0, w, y + 1, n, "gray_concrete" if what == "steam" else body)
    if what == "steam":
        c = round(n * .38)
        q = b.pick(1.6, 2, 2.7)
        cy = y + 2 + q
        for z in range(c, n + 1):          # the boiler
            for x in range(-3, 4):
                for yy in range(0, 8):
                    if math.hypot(x, y + 1 + yy - cy) <= q + .3:
                        b.set(x, y + 1 + yy, z, "gold_block" if (z - c) % 5 == 4 and math.hypot(x, y + 1 + yy - cy) > q - .8 else "black_concrete" if z == n else body)
        b.fill(0, round(cy + q) + 1, n - 2, 0, round(cy + q) + 2, n - 2, "black_concrete"), b.set(0, round(cy + q) + 3, n - 2, "campfire[lit=true]"), b.set(0, round(cy + q) + 1, (c + n) // 2, "gold_block")
        b.set(0, round(cy), n + 1, "pearlescent_froglight[axis=z]")
        b.fill(-w, y + 2, 0, w, y + 6, c, body), b.fill(-w + 1, y + 2, 0, w - 1, y + 5, c - 1, "air"), b.fill(-w - 1, y + 6, -1, w + 1, y + 6, c, "black_concrete")
        for x in (-w, w):
            b.fill(x, y + 4, 2, x, y + 5, c - 2, "air"), b.fill(x, y + 2, 0, x, y + 3, 0, "air")
        b.set(0, y + 2, c - 1, "furnace[facing=north,lit=true]"), b.set(1, y + 2, c - 1, "coal_block"), b.barrel(-1, y + 2, c - 1, "up", "village/village_toolsmith"), b.set(0, y + 3, c - 1, "lever[face=wall,facing=north,powered=false]")
        for x in range(-w + 1, w):         # the cow-catcher
            b.set(x, 1, n + 2, "iron_bars"), b.set(x, 1, n + 1, "gray_concrete"), b.set(x, 2, n + 1, "gray_concrete")
    else:
        h = b.pick(4, 4, 5)
        for z in range(0, n + 1):
            low = max(0, round((z - n + b.pick(3, 4, 6)) * (1 if what == "express" else 0)))
            top = y + 1 + max(1, h - low)
            b.fill(-w, y + 1, z, w, top, z, body)
            b.fill(-w + 1, y + 2, z, w - 1, top - 1, z, "air") if 0 < z < n - 1 and top - 1 >= y + 2 else None
            for x in (-w, w):
                b.set(x, y + 2, z, stripe + "_concrete")
                if h - low > 3 and z % 4 in (1, 2):
                    b.set(x, y + 4, z, "light_blue_stained_glass")
            if what == "express" and 0 < low < h:
                b.fill(-w + 1, top, z, w - 1, top, z, "light_blue_stained_glass" if low > 1 else body)
        if what == "diesel":
            b.fill(-w + 1, y + 4, n, w - 1, y + 4, n, "light_blue_stained_glass")
            for z in range(3, n - 4, 3):
                b.set(0, y + h + 2, z, "iron_trapdoor[facing=south,half=bottom,open=false]")
        for s in (-1, 1):
            b.set(s * (w - 1), y + 2, n + (what == "diesel"), "pearlescent_froglight[axis=z]") if what == "diesel" else b.set(s * w, y + 1, n, "pearlescent_froglight[axis=z]")
            m = n // 2
            b.fill(s * w, y + 2, m, s * w, y + 3, m, "air")
            for half, dy in (("lower", 0), ("upper", 1)):
                b.set(s * w, y + 2 + dy, m, sign("iron_door", facing="east" if s < 0 else "west", half=half, hinge="left", open=True))
            for i in range(1, y + 2):
                b.set(s * (w + 1), i, m, "ladder[facing=%s]" % ("west" if s < 0 else "east"))
                b.set(s * w, i, m, "gray_concrete", keep=True)
        for z in range(3, n - 5, 3):
            for x in range(-w + 1, w):
                seat(b, x, y + 2, z) if x and abs(z - n // 2) > 1 else None
        b.set(0, y + 2, 1, "chest[facing=south]"), b.chest(0, y + 2, 1, "south", "village/village_toolsmith")
    flags(b, n)


@kind("helicopter", ROADS + ("snowy", "end"))
def helicopter(b: Build) -> None:
    """A helicopter on its pad."""
    a, stripe = paint(b)
    k = b.pick(.7, 1, 1.35)
    S = lambda v: round(v * k)  # noqa: E731
    R = S(9)
    b.disc(0, 0, S(6), 0, 0, "gray_concrete"), b.disc(0, 0, S(6), 0, 0, "yellow_concrete", inner=S(6) - 1)
    f, cy = 2 + (k > .8), 2 + (k > .8) + S(2.4)
    for x in range(-S(4), S(4) + 1):       # the cabin
        for y in range(0, S(6) + 2):
            for z in range(-S(5), S(6) + 1):
                d = math.hypot(x / (3 * k + .3), (f + y - cy) / (2.6 * k + .3), z / (5 * k + .3))
                if d <= 1:
                    whole = d > 1 - .3 / k
                    glass = z > S(1) and f + y >= cy - 1
                    b.set(x, f + y, z, "light_blue_stained_glass" if whole and glass else (stripe if f + y == round(cy) - 1 else a) + "_concrete" if whole else "air")
    b.fill(-S(1.6), f, -S(2), S(1.6), f, S(3), "gray_concrete")
    seat(b, -1, f + 1, S(1)), seat(b, 1, f + 1, S(1)), b.chest(0, f + 1, -S(2), "south", "village/village_cartographer") if k > .8 else None
    for s in (-1, 1):
        x = s * round(3 * k + .3)
        for xx in (x, x - s):
            b.fill(xx, f + 1, 0, xx, f + 2, 0, "air")
        b.set(s * S(2.4), f, 0, "gray_concrete"), b.set(s * (S(2.4) + 1), f, 0, "smooth_quartz_slab[type=top]")
        b.fill(s * S(3), 1, -S(4), s * S(3), 1, S(4), "light_gray_concrete")         # skids
        for z in (-S(2), S(2)):
            b.fill(s * S(3), 2, z, s * S(3), f, z, "iron_bars"), b.fill(s * S(2), f, z, s * S(3), f, z, "gray_concrete")
        b.set(s * S(3), 1, S(4) + 1, "smooth_quartz_slab[type=bottom]")
    t = round(cy) + 1                      # the tail
    b.fill(0, t, -S(13), 0, t, -S(4), a + "_concrete"), b.fill(0, t - 1, -S(8), 0, t - 1, -S(4), a + "_concrete"), b.fill(0, t, -S(13), 0, t + S(3), -S(12), stripe + "_concrete"), b.fill(-S(2), t, -S(11), S(2), t, -S(11), stripe + "_concrete")
    for dy in (-1, 0, 1):
        b.set(1, t + S(2) + dy, -S(12), "light_gray_concrete")
    top = round(cy + 2.6 * k) + 1
    b.fill(0, round(cy + 1.6 * k), 0, 0, top + 1, 0, "polished_deepslate", keep=True), b.set(0, top + 2, 0, "iron_block")
    turn = b.rng.uniform(0, 1.57)
    blades = b.rng.choice((2, 4))
    for i in range(blades):
        ang = turn + i * 6.283 / blades
        line(b, (math.cos(ang), top + 2, math.sin(ang)), (math.cos(ang) * R, top + 2, math.sin(ang) * R), "gray_concrete")
    b.set(0, round(cy) - 1, S(5) + 1, "pearlescent_froglight[axis=z]") if b.get(0, round(cy) - 1, S(5)).name != "air" else None
    flags(b, 0)


@kind("aeroplane", ROADS + ("snowy",))
def aeroplane(b: Build) -> None:
    """An airliner, a jet or a little plane with a propeller, on a runway."""
    what = "jet" if b.size == "small" else b.rng.choice(("liner", "liner", "prop"))
    a, stripe = paint(b)
    if a in ("white", "gray"):
        a = "light_blue"
    n, q, span = b.pick((13, 1.3, 6), (20, 2.2, 11), (28, 2.7, 15))
    if what == "prop":
        n, span = round(n * .75), round(span * .95)
    white, cy = "white_concrete", b.pick(3, 5, 6)
    for x in range(-max(4, span // 2), max(4, span // 2) + 1):
        for z in range(-1, n + 2):
            b.set(x, 0, z, "white_concrete" if x == 0 and z % 4 < 2 or abs(x) == max(4, span // 2) else "gray_concrete")
    f = math.ceil(cy - q * .55)            # the floor of the cabin
    for z in range(0, n + 1):
        t = z / n
        r = q * (min(1, .35 + t * 1.9) if t < .35 else 1 if t < .82 else math.sqrt(max(.04, 1 - ((t - .82) / .2) ** 2)))
        lift = (1 - t / .35) * q * .55 if t < .35 else 0
        for x in range(-4, 5):
            for y in range(0, 12):
                d = math.hypot(x, y - cy - lift)
                if d <= r + .3:
                    skin = d > r - .75 or z in (0, n) or t < .3 or t > .93
                    glass = t > .84 and y >= cy and y < cy + 2 or .32 < t < .8 and y == f + 2 and z % 2 == 0 and abs(x) > 1
                    b.set(x, y, z, ("light_blue_stained_glass" if glass else a + "_concrete" if y == round(cy - .5) and abs(x) >= r - 1 else white) if skin else "gray_wool" if y == f else "air")
    for i in range(span + 1):              # wings, swept back
        back = round(i * (.55 if what != "prop" else .06))
        wide = max(1, round(n * .17 * (1 - i / span * .6)))
        z = round(n * (.56 if what != "prop" else .7)) - back
        for s in (-1, 1):
            if i >= q - .6:
                y = (cy - 1 if what != "prop" else cy + round(q)) + (i > span - 2 and what == "liner")
                b.fill(s * i, y, z - wide, s * i, y, z, white if i < span - 1 else a + "_concrete")
    for i in range(round(span * .42) + 1):
        for s in (-1, 1):
            b.fill(s * i, cy + round(q * .55), max(0, 1 - i // 2), s * i, cy + round(q * .55), max(0, 2 + n // 12 - i // 2), white)
    h = b.pick(4, 6, 8)
    for i in range(h):                     # the fin
        b.fill(0, cy + round(q * .8) + i, 0, 0, cy + round(q * .8) + i, max(1, round(n * .17 * (1 - i / h * .75))), a + "_concrete" if i > 1 else white)
    for s in (-1, 1):
        x = s * round(span * .42)
        z = round(n * .56 - span * .42 * .55) + 1
        if what == "liner":                # engines below the wings
            r = 1 if span < 14 else 1.4
            for zz in range(z - 3, z + 2):
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        if math.hypot(dx, dy) <= r + .2:
                            b.set(x + dx, cy - 2 - round(r) + dy, zz, "polished_deepslate" if zz in (z - 3, z + 1) and math.hypot(dx, dy) < r else a + "_concrete")
        w = s * max(2, round(q + 1))       # wheels
        z = round(n * .5)
        b.fill(w, 2, z, w, cy - 2, z, "iron_bars"), b.set(w, 1, z, "black_concrete"), b.set(w, 1, z - 1, "black_concrete") if span > 10 else None
        b.set(s * span, cy - 1 + (what == "liner"), round(n * .56) - round(span * .55), ("lime" if s > 0 else "red") + "_stained_glass") if what != "prop" else None
    b.fill(0, 2, round(n * .84), 0, math.ceil(cy - q), round(n * .84), "iron_bars"), b.set(0, 1, round(n * .84), "black_concrete")
    if what == "prop":
        b.set(0, cy, n + 1, "polished_deepslate")
        for d in range(-round(q) - 1, round(q) + 2):
            b.set(0, cy + d, n + 1, "dark_oak_log[axis=y]") if d else None
        for s in (-1, 1):
            line(b, (s * 2, cy - 1, round(n * .65)), (s * round(span * .5), cy + round(q), round(n * .65)), "iron_bars")
    if q > 2:                              # seats, a door and steps
        for z in range(round(n * .36), round(n * .76), 2):
            for x in (-1, 1):
                seat(b, x, f + 1, z, "dark_prismarine")
        z = round(n * .79)
        x = round(q)
        b.fill(1, f + 1, z, x + 1, f + 2, z, "air"), b.fill(1, f, z, x, f, z, "gray_wool")
        for i in range(f + 1):
            y = f - i
            if y < 1:
                break
            b.set(x + 1 + i, y, z, b.stair("stone_bricks", "west")), b.fill(x + 1 + i, 1, z, x + 1 + i, y - 1, z, "stone_bricks") if y > 1 else None
        b.chest(0, f + 1, round(n * .34), "south", "village/village_cartographer")
    flags(b, n)


@kind("space_shuttle", ROADS + ("end",))
def space_shuttle(b: Build) -> None:
    """An orbiter that has landed, or one on its tank ready for the start."""
    n, q = b.pick(12, 18, 26), b.pick(1.6, 2.4, 3.2)
    start = b.chance(.5)
    m = min(27, n + 2)

    def at(t, u, v):                       # along the hull, across it and up from its belly
        return (u, 3 + t, -v) if start else (u, round(q) + 1 + v, t)

    def put(t, u, v, block):
        b.set(*(round(c) for c in at(t, u, v)), block)
    for t in range(0, n + 1):
        s = t / n
        r = q * (1 if s < .75 else math.sqrt(max(.03, 1 - ((s - .75) / .27) ** 2)))
        for u in range(-5, 6):
            for v in range(-5, 6):
                if math.hypot(u, v) <= r + .3 and (v > -r * .7):
                    belly = v < -r * .3
                    glass = .8 < s < .9 and v > r * .2 and abs(u) < r
                    put(t, u, v, "black_concrete" if belly or s > .97 else "light_blue_stained_glass" if glass else "white_concrete")
        w = round(max(0, (1 - s / .62)) * b.pick(4, 6, 9)) if s < .62 else 0
        for u in range(1, w + 1):
            for sg in (-1, 1):
                p = tuple(round(c) for c in at(t, sg * (round(q) + u), -round(q * .5)))
                b.set(*p, "black_concrete" if u == w or t == 0 else "white_concrete")
        if s < .3:
            for v in range(round(q), round(q + (1 - s / .3) * b.pick(3, 5, 7)) + 1):
                put(t, 0, v, "white_concrete" if v < q + 3 else "black_concrete")
    for u, v in ((-1, 0), (1, 0), (0, 1)):  # engines
        put(-1, u * max(1, round(q * .5)), v * round(q * .5), "polished_deepslate")
    if start:
        z = 2 + round(q)                   # the tank and the boosters stand behind
        r = q * 1.1
        b.disc(0, z + round(r) - 1, r, 3, m, "orange_terracotta"), b.disc(0, z + round(r) - 1, r * .5, m + 1, m + 1, "orange_terracotta")
        for s in (-1, 1):
            x = s * (round(r) + 2)
            b.disc(x, z + round(r) - 1, 1, 2, m - 4, "white_concrete"), b.set(x, m - 3, z + round(r) - 1, "white_concrete"), b.disc(x, z + round(r) - 1, 1, 1, 1, "polished_deepslate")
        for x in range(-round(r) - 4, round(r) + 5):
            for zz in range(-round(q) - b.pick(3, 5, 7), z + round(2 * r) + 2):
                b.set(x, 0, zz, "gray_concrete" if (x + zz) % 6 else "yellow_concrete")
        b.fill(-1, 1, -1, 1, 2, z, "iron_block")
    else:
        for x in range(-round(q) - 3, round(q) + 4):
            for z in range(-3, n + 3):
                b.set(x, 0, z, "white_concrete" if x == 0 and z % 4 < 2 else "gray_concrete")
        for x, z in ((0, round(n * .8)), (-round(q), 3), (round(q), 3)):
            b.fill(x, 1, z, x, round(q) + 1, z, "iron_block", keep=True), b.set(x, 1, z, "black_concrete")
    flags(b, n)


SEA = ("ocean", "beach")


def hull(b: Build, n: int, w: int, y1: int, skin: str, stripe: str, floor: str, keel: int = -1, blunt: float = .35) -> list:
    """A boat's hull from ``keel`` to the deck at ``y1``; the bow is in the south.  Tells the half width at every ``z``."""
    wide = []
    for z in range(0, n + 1):
        t = z / n
        q = w * (math.sqrt(max(0, 1 - ((t - (1 - blunt)) / blunt) ** 2)) if t > 1 - blunt else 1 if t > .05 else .85)
        wide.append(max(0, round(q)))
        for y in range(keel, y1 + 1):
            p = max(0, round(q * (1 - .22 * (y1 - y))))
            for x in range(-p, p + 1):
                whole = abs(x) == p or y == keel or z in (0, n)
                b.set(x, y, z, stripe if whole and y == y1 - 1 else skin if whole or y < y1 - 1 else floor if y == y1 - 1 else "air")
    for z in range(1, n):                  # sides where the hull grows narrow
        for x in range(min(wide[z - 1], wide[z]), wide[z - 1] + 1):
            for s in (-1, 1):
                if b.empty(s * x, y1, z) and x >= wide[z]:
                    b.set(s * x, y1, z - (wide[z] < wide[z - 1]), skin)
    return wide


@kind("sailboat", SEA + ("swamp", "mangrove"), "surface")
def sailboat(b: Build) -> None:
    """A yacht with a mainsail and a jib."""
    a, stripe = paint(b)
    n, w, h = b.pick(9, 14, 20), b.pick(1, 2, 3), b.pick(11, 17, 24)
    hull(b, n, w, 1, "white_concrete", a + "_concrete", "spruce_planks", -1, .55)
    m = round(n * .58)
    b.fill(0, 1, m, 0, h, m, "stripped_spruce_log[axis=y]"), b.fill(0, 3, 1, 0, 3, m - 1, "stripped_spruce_log[axis=z]")
    for y in range(4, h):                  # the mainsail and the jib
        t = (y - 4) / (h - 4)
        for z in range(round(1 + t * (m - 2)), m):
            b.set(0, y, z, (a if y % 5 == 4 else "white") + "_wool")
        z1 = round(m + 1 + (1 - t) * (n - m - 1))
        if t < .8:
            for z in range(max(m + 1, z1 - 1 - round((1 - t) * (n - m) * .75)), z1 + 1):
                b.set(0, y, z, stripe + "_wool" if t > .6 else "white_wool")
    b.fill(0, 2, n, 0, 4, n, "spruce_fence"), b.set(0, h + 1, m, a + "_wool")
    b.fill(0, -3, 3, 0, -2, m, "gray_concrete")
    if w > 1:
        b.fill(-w + 1, 1, m - 5, w - 1, 2, m - 2, "white_concrete"), b.set(0, 1, m - 5, "air"), b.fill(-(w - 1), 2, m - 4, -(w - 1), 2, m - 3, "glass"), b.fill(w - 1, 2, m - 4, w - 1, 2, m - 3, "glass")
        b.set(-1, 1, 1, "barrel[facing=up]"), b.barrel(1, 1, 1, "up", "village/village_fisher"), b.set(0, 1, 2, "lever[face=floor,facing=north,powered=false]")
    b.entry = None


@kind("motorboat", SEA + ("swamp", "mangrove", "jungle"), "surface")
def motorboat(b: Build) -> None:
    """A speedboat, a fishing cutter or a rescue boat."""
    what = b.rng.choice(("speed", "cutter", "rescue"))
    a, stripe = paint(b)
    if what == "rescue":
        a, stripe = "orange", "white"
    n, w = b.pick(9, 14, 20), b.pick(2, 3, 4)
    top = 1 if what == "speed" else 2
    hull(b, n, w, top, a + "_concrete", stripe + "_concrete", "birch_planks", -1, .5)
    m, y = n // 2, top
    if what == "speed":
        b.fill(-w + 1, y, m + 2, w - 1, y, m + 2, "light_blue_stained_glass"), b.fill(-w + 1, y + 1, m + 1, w - 1, y + 1, m + 1, "light_blue_stained_glass")
        b.fill(-w + 1, y, m + 3, w - 1, y, n - 3, a + "_concrete")
        for z in range(2, m, 3):
            for x in range(-w + 1, w):
                seat(b, x, y, z, "smooth_quartz") if x or w < 3 else None
        b.set(-w + 1, y, m, "lever[face=floor,facing=north,powered=false]")
    else:
        b.fill(-w + 1, y, m - 1, w - 1, y + 3, m + 3, "white_concrete"), b.fill(-w + 2, y, m, w - 2, y + 2, m + 2, "air")
        b.fill(-w + 1, y + 2, m, -w + 1, y + 2, m + 2, "light_blue_stained_glass"), b.fill(w - 1, y + 2, m, w - 1, y + 2, m + 2, "light_blue_stained_glass"), b.fill(-w + 2, y + 2, m + 3, w - 2, y + 2, m + 3, "light_blue_stained_glass")
        b.fill(0, y, m - 1, 0, y + 1, m - 1, "air"), b.fill(0, y + 4, m, 0, y + b.pick(6, 8, 10), m, "iron_bars"), b.set(0, y + b.pick(7, 9, 11), m, "sea_lantern")
        b.set(0, y, m + 2, "lever[face=wall,facing=north,powered=false]"), b.set(w - 2, y, m, "chest[facing=west]"), b.chest(w - 2, y, m, "west", "village/village_fisher")
        if what == "cutter":
            for s in (-1, 1):              # booms with nets
                line(b, (s * w, y + 1, m - 2), (s * (w + b.pick(3, 4, 6)), y + b.pick(5, 7, 9), m - 2), "spruce_fence")
                b.fill(s * (w + b.pick(3, 4, 6)), 0, m - 2, s * (w + b.pick(3, 4, 6)), y + b.pick(4, 6, 8), m - 2, "chain[axis=y]")
            b.set(-1, y, 2, "barrel[facing=up]"), b.set(1, y, 2, "barrel[facing=up]"), b.barrel(0, y, 1, "up", "village/village_fisher")
        else:
            for s in (-1, 1):
                for z in range(2, n - 4, 3):
                    b.set(s * (w + 1), y, z, "red_wool" if z % 2 else "white_wool")
            b.set(0, y, 2, "red_bed[facing=north,part=foot]"), b.bed(0, y, 2, "north", "red")
    b.fill(-1, 0, -1, 1, 1 if w > 2 else 0, -1, "gray_concrete"), b.set(0, -1, -1, "polished_deepslate")
    b.entry = None


@kind("ferry", SEA, "surface")
def ferry(b: Build) -> None:
    """A ferry that carries cars below and people above."""
    a, stripe = paint(b)
    n, w = b.pick(16, 22, 30), b.pick(4, 5, 7)
    hull(b, n, w, 1, a + "_concrete", "white_concrete", "gray_concrete", -2, .22)
    for z in range(2, n - 6):              # sides and the deck above
        for x in (-w, w):
            b.fill(x, 1, z, x, 4, z, "white_concrete" if z % 4 else a + "_concrete")
            if z % 4 in (1, 2):
                b.set(x, 3, z, "glass")
    b.fill(-w, 5, 2, w, 5, n - 7, "birch_planks"), b.ring(-w, 2, w, n - 7, 6, 6, "iron_bars")
    c0 = n - b.pick(11, 12, 13)
    b.fill(-w + 1, 6, c0, w - 1, 9, n - 8, "white_concrete"), b.fill(-w + 2, 6, c0 + 1, w - 2, 8, n - 9, "air"), b.ring(-w + 1, c0, w - 1, n - 8, 8, 8, "light_blue_stained_glass")
    b.fill(0, 6, c0, 0, 7, c0, "air"), b.set(0, 6, n - 9, "lever[face=wall,facing=north,powered=false]"), b.chest(-w + 2, 6, c0 + 1, "south", "village/village_fisher"), b.fill(-1, 9, n - 8, 1, 9, n - 8, "white_concrete")
    z = c0 - 3
    b.fill(-1, 6, z, 1, 9, z + 1, a + "_concrete"), b.fill(-1, 10, z, 1, 10, z + 1, "black_concrete"), b.set(0, 11, z, "campfire[lit=true]")
    for zz in range(4, c0 - 4, 2):
        for x in range(-w + 2, w - 1):
            if x and abs(x) != w - 2:
                seat(b, x, 6, zz, "birch")
    for y in range(1, 6):
        b.set(-w + 1, y, 3, "ladder[facing=east]")
    b.fill(-w, 1, 3, -w, 5, 3, "white_concrete"), b.set(-w + 1, 5, 3, "ladder[facing=east]"), b.set(-w + 1, 6, 3, "air")
    dyes = b.rng.sample(DYES, 6)           # the cars
    i = 0
    for z in range(3, n - 9, 6):
        for x in ([-w + 3, w - 3] if w > 4 else [1]):
            c = dyes[i % 6] + "_concrete"
            i += 1
            b.fill(x - 1, 1, z, x + 1, 1, z + 3, c), b.fill(x - 1, 2, z + 1, x + 1, 2, z + 2, "light_blue_stained_glass")
            for dz in (0, 3):
                b.set(x - 1, 1, z + dz, "black_concrete"), b.set(x + 1, 1, z + dz, "black_concrete")
    b.entry = None
