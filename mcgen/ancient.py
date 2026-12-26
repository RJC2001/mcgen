"""Buildings of the ancients: Egypt, Mesopotamia, the Maya, Greece, Rome and China."""

from __future__ import annotations

import math

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import Room, battlement, furnish, gable, surroundings
from .shapes import column, liquid, rim, shell

# Sandstone belongs where sand is; quartz suits any place.
_LOCAL = {"desert": (("sandstone", "smooth_red_sandstone"), ("sandstone", "smooth_quartz")), "beach": (("sandstone", "smooth_quartz"), ("smooth_quartz", "sandstone")),
          "badlands": (("red_sandstone", "smooth_red_sandstone"), ("red_sandstone", "smooth_quartz")),
          "wooded_badlands": (("bricks", "smooth_quartz"), ("smooth_quartz", "bricks")),
          "savanna": (("mud_bricks", "smooth_quartz"), ("smooth_quartz", "mud_bricks")),
          "jungle": (("mossy_stone_bricks", "smooth_quartz"), ("smooth_quartz", "mossy_stone_bricks")),
          "swamp": (("mossy_stone_bricks", "polished_andesite"), ("smooth_quartz", "mossy_stone_bricks")),
          "mangrove": (("mud_bricks", "smooth_quartz"), ("smooth_quartz", "mud_bricks")),
          "pale_garden": (("tuff_bricks", "smooth_quartz"), ("smooth_quartz", "tuff_bricks"))}


def _stone(b: Build) -> tuple[str, str]:
    """The stone of walls and that of ornaments."""
    st = b.style
    local = _LOCAL.get(st.key) or _LOCAL.get(st.family)
    if local:
        return b.rng.choice(local)
    if st.hot or st.family in ("end", "deep_dark", "ocean"):
        return st.stone, st.accent if st.accent not in B.WOODS else st.stone
    return b.rng.choice((("smooth_quartz", "polished_andesite"), ("polished_diorite", "stone_bricks"), ("stone_bricks", "smooth_quartz")))


def _pillar(stone: str) -> str:
    return {"smooth_quartz": "quartz_pillar", "polished_diorite": "polished_diorite", "purpur_block": "purpur_pillar"}.get(
        stone, B.full(stone))


@kind("sphinx", ("desert", "badlands"))
def sphinx(b: Build) -> None:
    s, t = _stone(b)
    k = b.pick(1, 1, 2)
    wall, dark = b.aged(s), B.full(t)
    long, w = b.pick(12, 17, 20), b.pick(2, 3, 4)
    high = b.pick(3, 4, 6)
    b.fill(-w - 2, 0, -long, w + 2, 0, 5 * k + 1, wall)                      # the slab it lies on
    b.fill(-w, 1, -long + 1, w, high, -1, wall)                             # the body
    rim(b, -w, -long + 1, w, -1, high, s)
    b.fill(-w + 1, high, -long + 2, w - 1, high, -2, wall)
    for side in (-1, 1):
        x = side * w
        b.fill(x, 1, -1, x - side * (k - 1), k, 4 * k, wall)                 # paws
        b.fill(x + side, 1, -long + 2, x + side, high - 2, -long + 5 + k, wall)   # haunches
        b.set(x, 1, 4 * k + 1, b.stair(s, "north"))
    h, c = high + b.pick(1, 1, 2), b.pick(1, 2, 3)
    top = h + 2 * c
    b.fill(-c, 1, -c - 1, c, h, 0, wall)                                    # the chest and the neck
    b.fill(-c, h, -c - 1, c, top, 1, wall)                                  # the head
    for y in range(h, top + 1):                                             # the striped cloth
        stripe = dark if (y - h) % 2 else "gold_block" if b.size == "large" else B.full(s)
        wide = c + 1 if y < top else c
        for x in (-wide, wide):
            b.fill(x, y, -c - 1, x, y, 0, stripe)
        b.fill(-c, y, -c - 2, c, y, -c - 2, stripe)
    b.fill(-c, top + 1, -c, c, top + 1, 0, dark)
    for x in (-max(1, c - 1), max(1, c - 1)):
        b.set(x, top - max(1, c - 1), 1, "black_terracotta")
    b.fill(0, h, 2, 0, h, 2, dark)                                          # the beard
    b.set(0, h - 1, 1, dark)
    # a chamber in the body, entered between the paws
    b.fill(-1, 1, -long + 3, 1, 2 if b.size == "small" else 3, -c - 3, "air")
    b.fill(0, 1, -c - 3, 0, 2, 1, "air")
    b.chest(0, 1, -long + 3, "south", "desert_pyramid")
    b.torch(-1, 2, -long + 3, "east")
    b.entry = (0, 5 * k + 2)
    surroundings(b, 2)


@kind("obelisk")
def obelisk(b: Build) -> None:
    s, t = _stone(b)
    high, r = b.pick(12, 18, 25), b.pick(1, 1, 2)
    base = r + 3
    b.fill(-base, 0, -base, base, 0, base, b.aged(s))
    rim(b, -base + 1, -base + 1, base - 1, base - 1, 1, s)
    b.fill(-r - 1, 1, -r - 1, r + 1, 2, r + 1, B.full(t))
    for y in range(3, high):
        rr = r if y < high * .55 or r == 1 else r - 1
        b.fill(-rr, y, -rr, rr, y, rr, b.aged(s))
        if y % 3 == 0:                     # carved signs on every side
            for x, z in ((0, rr), (0, -rr), (rr, 0), (-rr, 0)):
                b.set(x, y, z, "chiseled_red_sandstone" if s == "sandstone" else "chiseled_sandstone" if "sandstone" in s else
                      "chiseled_stone_bricks")
    r = 1
    rim(b, -r, -r, r, r, high, t)
    b.set(0, high, 0, B.full(t))
    b.set(0, high + 1, 0, "gold_block")
    b.set(0, high + 2, 0, "lightning_rod[facing=up]")
    for x in (-base, base):
        for z in (-base, base):
            b.set(x, 1, z, B.full(t))
            b.lamp(x, 2, z)
    b.entry = (0, base + 1)
    surroundings(b, 3, lamps=0)


@kind("tomb", ("desert", "badlands", "beach"))
def tomb(b: Build) -> None:
    """A pharaoh's tomb: a low house above and painted chambers below."""
    s, t = _stone(b)
    w, d = b.pick(4, 5, 7), b.pick(4, 5, 6)
    wall = b.aged(s)
    for y in range(0, 5):
        lean = y // 2
        b.fill(-w + lean, y, -d + lean, w - lean, y, d - lean, wall)
    b.fill(-1, 1, 0, 1, 3, d, "air")
    b.fill(-2, 4, d - 1, 2, 4, d - 1, B.full(t))
    for x in (-2, 2):
        b.fill(x, 1, d, x, 4, d, B.full(t))
        b.fill(x, 1, d + 1, x, 3, d + 1, _pillar(s))
        b.lamp(x, 4, d + 1)
    battlement(b, -w + 2, -d + 2, w - 2, d - 2, 5, s)
    # the way down
    deep = b.pick(4, 5, 5)
    long = b.pick(10, 14, 20)
    b.fill(-w, -deep - 1, d - 2 - long - 2, w, -1, d - 2, wall)
    for i in range(deep):
        z = d - 3 - i
        b.fill(0, -i + 1 - 1, z, 0, 2 - i, z, "air")
        b.set(0, -i, z, b.stair(s, "south"))
    z1, z0 = d - 3 - deep, d - 2 - long - 1
    room = Room(b, -w + 1, z0, w - 1, z1, -deep, deep - 1)
    b.fill(-w + 1, -deep, z0, w - 1, -2, z1, "air")
    b.fill(-w + 1, -deep - 1, z0, w - 1, -deep - 1, z1, [(B.full(t), 1), (B.full(s), 3)])
    for z in range(z0 + 1, z1, 3):
        for x in (-w + 2, w - 2):
            b.fill(x, -deep, z, x, -2, z, _pillar(s))
    for x in range(-w + 1, w):             # a band of colours along the walls
        for z in (z0 - 1, z1 + 1):
            if not b.empty(x, -deep + 1, z):
                b.set(x, -deep + 1, z, ("blue_terracotta", "yellow_terracotta", "red_terracotta")[x % 3])
    b.fill(-1, -deep, z0 + 1, 1, -deep, z0 + 3, B.full(t))
    b.fill(0, -deep + 1, z0 + 1, 0, -deep + 1, z0 + 3, "gold_block" if b.size == "large" else "yellow_terracotta")
    b.set(0, -deep + 1, z0 + 1, "carved_pumpkin[facing=south]" if b.chance(.2) else "blue_terracotta")
    room.keep(0, z1, 1)
    furnish(room, ["chest:desert_pyramid", "pots", "pots", "chest:desert_pyramid", "pots", "gold_block", "pots"])
    for x, way in ((-w + 1, "east"), (w - 1, "west")):
        b.torch(x, -deep + 2, (z0 + z1) // 2, way)
    b.entry = (0, d + 1)
    surroundings(b, 2)


@kind("ziggurat")
def ziggurat(b: Build) -> None:
    st = b.style
    s = "mud_bricks" if not (st.hot or st.family in ("end", "deep_dark", "ocean")) else st.stone
    t = "bricks" if s == "mud_bricks" else _stone(b)[1]
    r, tiers = b.pick(8, 11, 14), b.pick(3, 3, 4)
    h, y = b.pick(3, 4, 4), 0
    for i in range(tiers):
        q = r - 3 * i
        b.fill(-q, y, -q, q, y + h - 1, q, b.aged(s))
        for x in range(-q, q + 1):         # flat buttresses
            for z in range(-q, q + 1):
                if (x in (-q, q) or z in (-q, q)) and (x + z) % 3 == 0:
                    b.fill(x, y, z, x, y + h - 1, z, "packed_mud" if s == "mud_bricks" else B.full(t))
        b.ring(-q, -q, q, q, y + h - 1, y + h - 1, B.full(t))
        for x in (-q, q):
            for z in (-q, q):
                b.lamp(x, y + h, z)
        y += h
    for i, yy in enumerate(range(0, y)):   # one long stair to the top
        z = r + 1 - i if i < r else 1
        b.fill(-1, yy + 1, z, 1, yy + 3, z, "air")
        b.fill(-1, 0, z, 1, yy - 1, z, B.full(s)) if yy else None
        for x in (-1, 0, 1):
            b.set(x, yy, z, b.stair(s, "north"))
    # hanging gardens on the steps
    leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves"
    for i in range(tiers - 1):
        q, top = r - 3 * i, h * (i + 1)
        for a in range(-q + 1, q):
            for x, z in ((a, -q + 1), (-q + 1, a), (q - 1, a)):
                if b.chance(.4) and b.empty(x, top, z):
                    b.set(x, top, z, leaf)
    # the shrine on top
    q = max(3, r - 3 * tiers)
    room = shell(b, -q, y, -q, q, y + 4, q, b.aged("blue_terracotta" if s == "mud_bricks" else s), B.full(t), B.full(s))
    b.fill(0, y + 1, q, 0, y + 2, q, "air")
    b.fill(-1, y + 1, q + 1, 1, y + 3, q + 1, "air", keep=True)
    battlement(b, -q, -q, q, q, y + 5, t)
    room.keep(0, q - 1)
    b.set(0, y + 1, -q + 1, "gold_block")
    furnish(room, ["chest:desert_pyramid", "pots", "candle[candles=3,lit=true]", "lamp", "pots"])
    b.entry = (0, r + 2)
    surroundings(b, 1)


@kind("step_pyramid", ("jungle", "swamp", "forest", "lush_caves", "mangrove"))
def step_pyramid(b: Build) -> None:
    """A pyramid of the Maya with four stairs and a temple on it."""
    st = b.style
    s = st.stone if st.hot or st.family in ("end", "deep_dark", "ocean") else "mossy_stone_bricks" if b.chance(.5) else "stone_bricks"
    steps_, high = b.pick(3, 4, 5), 2
    r = b.pick(4, 5, 4) + steps_ * 2
    for i in range(steps_):
        q = r - 2 * i
        b.fill(-q, i * high, -q, q, i * high + 1, q, b.aged(s))
        b.ring(-q, -q, q, q, i * high + 1, i * high + 1, "chiseled_stone_bricks" if i % 2 else B.full(s))
    top = steps_ * high
    for way, (dx, _, dz) in B.SIDES.items():
        for y in range(0, top):
            far = r + 1 - y
            for w in (-2, -1, 0, 1, 2):
                x, z = dx * far + dz * w, dz * far + dx * w
                b.fill(x, 0, z, x, y, z, b.mix(b.aged(s)))
                if abs(w) < 2:
                    b.set(x, y, z, b.stair(s, B.OPPOSITE[way]))
                    b.fill(x, y + 1, z, x, y + 3, z, "air")
    q = 3
    room = shell(b, -q, top - 1, -q, q, top + 4, q, b.aged(s), B.full(s))
    for dx, _, dz in B.SIDES.values():
        b.fill(dx * q, top, dz * q, dx * q, top + 2, dz * q, "air")
    rim(b, -q, -q, q, q, top + 4, s)
    b.fill(-1, top + 5, -1, 1, top + 5, 1, b.aged(s))
    b.fill(-1, top + 6, 0, 1, top + 6, 0, "chiseled_stone_bricks")
    b.set(0, top, 0, "chiseled_stone_bricks")
    b.set(0, top + 1, 0, "candle[candles=4,lit=true]")
    room.keep(0, 0, 0)
    for spot in ((0, 2), (0, -2), (2, 0), (-2, 0), (0, 1), (0, -1)):
        room.taken.add(spot)
    furnish(room, ["chest:jungle_temple", "pots", "pots"])
    # a hidden chamber below
    low = shell(b, -3, 0, -3, 3, 4, 3, b.aged(s), B.full(s))
    furnish(low, ["chest:jungle_temple", "chest:jungle_temple", "emerald_block" if b.size == "large" else "pots", "pots", "cobweb"])
    for y in range(1, top):
        b.set(2, y, -2, "air")
    for y in range(1, top):
        b.set(2, y, -2, "ladder[facing=south]")
        if not B.is_full(b.get(2, y, -3).name):
            b.set(2, y, -3, B.full(s))
    b.entry = (0, r + 2)
    surroundings(b, 1)


@kind("roman_villa")
def roman_villa(b: Build) -> None:
    st = b.style
    s, t = _stone(b)
    roof = "bricks" if not st.hot else st.roof
    w, d = b.pick(6, 8, 11), b.pick(5, 7, 10)
    b.fill(-w, 0, -d, w, 0, d, B.full(s))
    # four wings around a court
    depth = 4 if b.size != "large" else 5
    b.fill(-w, 1, -d, w, 4, d, "air")
    b.ring(-w, -d, w, d, 1, 4, [("white_terracotta" if not st.hot else st.wall, 1)])
    b.ring(-w, -d, w, d, 1, 1, "red_terracotta" if not st.hot else B.full(t))
    cw, cd = w - depth + 1, d - depth + 1
    for x in range(-cw, cw + 1):           # the colonnade
        for z in range(-cd, cd + 1):
            if (x in (-cw, cw) or z in (-cd, cd)) and (x + cw) % 3 == 0 and (z + cd) % 3 == 0:
                b.fill(x, 1, z, x, 4, z, _pillar(s))
    for x in range(-w, w + 1):             # a roof that falls towards the court
        for z in range(-d, d + 1):
            inside = abs(x) < cw and abs(z) < cd
            if not inside:
                near = min(w - abs(x), d - abs(z))
                rise = min(max(abs(x) - cw, abs(z) - cd), 1 + near)
                b.set(x, 5 + rise // 2, z, b.slab(roof, "top" if rise % 2 else "bottom"))
                if rise > 1:
                    b.fill(x, 5, z, x, 4 + rise // 2, z, "white_terracotta" if near == 0 else "air", keep=near != 0)
    pool_w, pool_d = max(1, cw - 2), max(1, cd - 2)
    b.fill(-pool_w, 0, -pool_d, pool_w, 0, pool_d, liquid(b))
    b.fill(-pool_w, -1, -pool_d, pool_w, -1, pool_d, [("light_blue_terracotta", 1), ("blue_terracotta", 1)])
    for x in (-cw + 1, cw - 1):
        for z in (-cd + 1, cd - 1):
            b.set(x, 1, z, "potted_flowering_azalea_bush" if not st.hot else "candle[candles=2,lit=true]")
    b.fill(0, 1, d, 0, 2, d, "air")
    for x in (-1, 1):
        b.fill(x, 1, d + 1, x, 3, d + 1, _pillar(s))
    b.fill(-1, 4, d + 1, 1, 4, d + 1, b.slab(s))
    for x in range(-w + 2, w - 1, 3):
        b.set(x, 3, -d, st.glass)
    back = Room(b, -w + 1, -d + 1, w - 1, -cd - 1, 1, 3)
    for x in range(-cw, cw + 1, 3):
        back.keep(x, -cd - 1)
    furnish(back, ["bed", "chest:village/village_temple", "pots", "bed", "shelf", "crafting_table", "pots", "table"])
    for side in (-1, 1):
        x0, x1 = sorted((side * (cw + 1), side * (w - 1)))
        wing = Room(b, x0, -cd, x1, cd, 1, 3)
        furnish(wing, ["counter", "pots", "smoker" if side > 0 else "loom", "barrel:village/village_plains_house"])
        b.torch(side * (w - 1), 3, 0, "west" if side > 0 else "east")
    b.entry = (0, d + 2)
    surroundings(b, 2, trees=b.pick(0, 1, 2))


@kind("baths")
def baths(b: Build) -> None:
    st = b.style
    s, t = _stone(b)
    w, d = b.pick(6, 8, 11), b.pick(5, 7, 9)
    wall, h = b.aged(s), b.pick(4, 5, 6)
    room = shell(b, -w, 1, -d, w, h + 1, d, wall, [(B.full(t), 1), (B.full(s), 1)])
    b.fill(-w, 0, -d, w, 0, d, wall)
    b.fill(-w, -1, -d, w, -1, d, wall)
    q, p = w - 3, d - 3                    # the pool, warm because of what burns below
    b.fill(-q, 0, -p, q, 1, p, liquid(b))
    b.fill(-q, -1, -p, q, -1, p, [("light_blue_terracotta", 2), ("cyan_terracotta", 1)])
    for x in range(-q, q + 1):
        for z in (-p, p):
            b.set(x, 0, z, B.full(s))
            b.set(x, 1, z, B.full(s))
    for x in range(-w + 2, w - 1, 3):      # arched windows
        for z in (-d, d):
            if abs(x) > 1 or z < 0:
                b.fill(x, 3, z, x, h - 1, z, st.glass)
    for x in (-q - 1, q + 1):
        for z in range(-d + 2, d, 3):
            b.fill(x, 2, z, x, h, z, _pillar(s))
    rise = min(q, p)
    b.fill(-q, h + 1, -p, q, h + 1, p, "air")
    for i in range(rise + 1):              # a vault with an opening
        if i < rise:
            b.ring(-q + i, -p + i, q - i, p - i, h + 1 + i, h + 1 + i, B.full(s))
            rim(b, -q + i - 1, -p + i - 1, q - i + 1, p - i + 1, h + 2 + i - 1, t)
            b.ring(-q + i, -p + i, q - i, p - i, h + 1 + i, h + 1 + i, B.full(s))
    b.fill(-1, 2, d, 1, 4, d, "air")
    for x in (-2, 2):
        column(b, x, d + 2, 1, 5, s, _pillar(s))
    b.fill(-3, 0, d + 1, 3, 0, d + 3, B.full(s))
    b.fill(-3, 6, d + 1, 3, 6, d + 3, b.slab(t))
    b.fill(-1, 1, d + 1, 1, 1, d + 1, b.stair(s, "north"))
    for x in (-w + 1, w - 1):
        b.lamp(x, 2, -d + 1)
        b.lamp(x, 2, d - 1)
    room.y, room.h = 2, h - 2
    furnish(room, ["pots", "chest:village/village_temple", "pots", "plant"])
    b.entry = (0, d + 4)
    surroundings(b, 1)


def _arena(b: Build, rx, rz, rows, s, t, half: bool) -> None:
    """Rows of seats rising around sand; ``half`` leaves out the south."""
    st = b.style
    sand = st.ground if st.ground in B.SAND else "coarse_dirt" if st.ground in B.SOIL else st.path
    for x in range(-rx - rows, rx + rows + 1):
        for z in range(-rz - rows, rz + rows + 1):
            far = math.hypot(x / rx, z / rz)
            i = math.floor((far - 1) * (rx + rz) / 2 + .5)
            if half and z > 1:
                continue
            if i < 0:
                b.set(x, 0, z, sand)
                b.fill(x, 1, z, x, 6, z, "air")
            elif i < rows:
                ring_ = i % 4 == 3
                b.fill(x, 0, z, x, i + 1, z, B.full(t if ring_ else s))
                if not ring_:
                    way = ("east" if x < 0 else "west") if abs(x) / rx > abs(z) / rz else ("south" if z < 0 else "north")
                    b.set(x, i + 1, z, b.stair(s, B.OPPOSITE[way]))
                b.fill(x, i + 2, z, x, i + 4, z, "air")


@kind("colosseum")
def colosseum(b: Build) -> None:
    s, t = _stone(b)
    rx, rz, rows = b.pick((5, 5, 4), (7, 6, 5), (9, 7, 5))
    _arena(b, rx, rz, rows, s, t, False)
    storeys, h = b.pick(1, 2, 2), 5
    ox, oz = rx + rows + 1, rz + rows + 1
    for x in range(-ox - 1, ox + 2):       # the wall outside, of arches
        for z in range(-oz - 1, oz + 2):
            far = math.hypot(x / (ox - .4), z / (oz - .4))
            if 1 - .5 / ox <= far <= 1 + .85 / ox:
                a = math.degrees(math.atan2(z, x)) % 360
                n = b.pick(16, 20, 24)
                open_ = (a * n / 360) % 1
                for y in range(0, storeys * h + 2):
                    gap = .22 < open_ < .78 and 1 <= y % h <= 3 and y < storeys * h
                    b.set(x, y, z, "air" if gap else B.full(t) if y % h == 0 else b.mix(b.aged(s)))
                broken = storeys > 1 and x > ox * .3 and z > 0
                if broken:                 # the side that fell long ago
                    b.fill(x, h + 1, z, x, storeys * h + 1, z, "air")
    for z in range(rz - 1, oz + 2):        # gates
        for side in (-1, 1):
            b.fill(-1, 1, side * z, 1, 3, side * z, "air")
            b.fill(-1, 0, side * z, 1, 0, side * z, B.full(s))
    for side in (-1, 1):
        b.fill(-1, 1, side * (rz + 1), 1, 3, side * (rz + 1), "iron_bars" if side < 0 else "air")
    for x, z in ((-2, -2), (2, 2)):
        b.set(x, 1, z, b.fence())
        b.set(x, 2, z, "target")
    b.chest(0, 1, 0, "south", "village/village_weaponsmith")
    b.entry = (0, oz + 2)
    surroundings(b, 1, lamps=0)


@kind("amphitheatre")
def amphitheatre(b: Build) -> None:
    s, t = _stone(b)
    rx, rows = b.pick((4, 5), (6, 6), (8, 7))
    _arena(b, rx, rx, rows, s, t, True)
    z0 = 3                                             # the stage
    b.fill(-rx - 1, 0, z0, rx + 1, 1, z0 + 4, B.full(s))
    b.fill(-rx, 1, z0, rx, 1, z0 + 3, B.full("spruce"))
    b.fill(-rx - 1, 0, 2, rx + 1, 0, 2, B.full(s))
    h = b.pick(5, 6, 8)
    b.fill(-rx - 1, 2, z0 + 4, rx + 1, h, z0 + 4, b.aged(s))
    for x in range(-rx, rx + 1, 2 if rx % 2 == 0 else 3):
        b.fill(x, 2, z0 + 3, x, h - 1, z0 + 3, _pillar(s))
    b.fill(-rx - 1, h, z0 + 2, rx + 1, h, z0 + 4, B.full(t))
    b.fill(-rx - 1, h + 1, z0 + 2, rx + 1, h + 1, z0 + 4, b.slab(s))
    b.fill(-1, 2, z0 + 4, 1, 4, z0 + 4, "air")
    b.set(0, 2, z0 + 1, "note_block")
    for x in (-rx - 1, rx + 1):
        b.lamp(x, 2, z0)
    for x in (-2, 2):
        b.set(x, 5, z0 + 3, State(b.style.dye + "_wall_banner", (("facing", "north"),)), keep=True)
    b.entry = (0, z0 + 6)
    b.fill(-1, 1, z0 + 5, 1, 1, z0 + 5, b.stair(s, "north"))
    surroundings(b, 1)


@kind("triumphal_arch")
def triumphal_arch(b: Build) -> None:
    st = b.style
    s, t = _stone(b)
    w, d, h = b.pick((5, 2, 9), (7, 2, 12), (10, 3, 16))
    gate_ = b.pick(1, 2, 3)
    b.fill(-w, 0, -d, w, h, d, b.aged(s))
    tall = h - b.pick(3, 4, 5)
    for x in range(-gate_, gate_ + 1):     # the big arch
        top = tall - (0 if abs(x) < gate_ else 1)
        b.fill(x, 1, -d, x, top, d, "air")
        for z in range(-d, d + 1):
            if abs(x) == gate_:
                b.set(x, top, z, b.stair(s, "west" if x < 0 else "east", "top"))
    b.fill(-gate_, 0, -d, gate_, 0, d, B.full(t))
    if b.size != "small":                  # and two small ones
        for side in (-1, 1):
            x = side * (gate_ + 1 + (w - gate_) // 2)
            b.fill(x, 1, -d, x, tall - 4, d, "air")
            if b.size == "large":
                b.fill(x - side, 1, -d, x - side, tall - 4, d, "air")
    for z in (-d - 1, d + 1):
        for x in (-w, -gate_ - 1, gate_ + 1, w):
            b.fill(x, 0, z, x, tall + 1, z, _pillar(s))
            b.set(x, 0, z, B.full(t))
        b.fill(-w, tall + 2, z, w, tall + 2, z, b.slab(t, "top"))
        b.fill(-w + 1, tall + 3, z // abs(z) * d, w - 1, h - 1, z // abs(z) * d, [(B.full(t), 1), (B.full(s), 1)])
    b.fill(-w, h, -d - 1, w, h, d + 1, b.slab(t, "top"), keep=True)
    b.fill(-1, h + 1, -1, 1, h + 1, 1, B.full(s))      # riders on top
    for x in (-w + 1, 0, w - 1):
        b.set(x, h + 1 + (x == 0), 0, "gold_block")
        b.set(x, h + 2 + (x == 0), 0, "gold_block" if x == 0 else b.fence(s))
    for x in (-gate_ - 2, gate_ + 2):
        b.set(x, tall - 1, d + 1, State(st.dye + "_wall_banner", (("facing", "south"),)))
    b.entry = (0, d + 2)
    surroundings(b, 2)


@kind("aqueduct")
def aqueduct(b: Build) -> None:
    s, t = _stone(b)
    span, n = 6, b.pick(2, 3, 5)
    long, h = span * n, b.pick(7, 10, 14)
    tiers = 1 if b.size == "small" else 2
    for tier_ in range(tiers):
        y0, y1 = (0, h) if tiers == 1 else ((0, h // 2) if tier_ == 0 else (h // 2 + 1, h))
        for x in range(0, long + 1):
            u = x % span
            for z in (-1, 0, 1):
                if u == 0:
                    b.fill(x, y0, z, x, y1, z, b.aged(s))
                    if tier_ == 0:
                        b.fill(x, 0, -2, x, 1, 2, B.full(t))
                elif u in (1, 5):
                    b.fill(x, y1 - 2, z, x, y1, z, b.aged(s))
                    b.set(x, y1 - 2, z, b.stair(s, "west" if u == 1 else "east", "top"))
                elif u in (2, 4):
                    b.fill(x, y1 - 1, z, x, y1, z, b.aged(s))
                    b.set(x, y1 - 1, z, b.stair(s, "west" if u == 2 else "east", "top"))
                else:
                    b.set(x, y1, z, B.full(t))
        for x in range(0, long + 1):
            for z in (-2, 2):
                b.set(x, y1, z, b.slab(t, "top"))
    for x in range(0, long + 1):           # the channel
        end = x in (0, long)
        b.set(x, h + 1, 0, B.full(s) if end else liquid(b))
        for z in (-1, 1):
            b.set(x, h + 1, z, B.full(s))
            b.set(x, h + 2, z, b.slab(t), keep=True) if x % span == 0 else None
    b.entry = None
    surroundings(b, 2, trees=b.pick(0, 1, 2))


@kind("great_wall")
def great_wall(b: Build) -> None:
    """A piece of a long wall with a watchtower, going over a hill."""
    st = b.style
    s = "stone_bricks" if not (st.hot or st.flat or st.family in ("end", "ocean", "deep_dark")) else st.stone
    half, w = b.pick(8, 12, 15), 2
    h = b.pick(4, 5, 6)
    for x in range(-half, half + 1):
        lift = round(2.5 * (1 - math.cos((x + half) / half * math.pi)) / 2 * b.pick(.6, 1, 1.4)) if abs(x) > 3 else \
            round(2.5 * b.pick(.6, 1, 1.4))
        top = h + lift
        b.fill(x, 0, -w, x, top, w, b.aged(s))
        b.fill(x, top + 1, -w + 1, x, top + 4, w - 1, "air")
        for z in (-w, w):
            b.set(x, top + 1, z, B.full(s))
            b.set(x, top + 2, z, B.full(s) if x % 2 else "air")
        nxt = round(2.5 * (1 - math.cos((x + 1 + half) / half * math.pi)) / 2 * b.pick(.6, 1, 1.4)) if abs(x + 1) > 3 else \
            round(2.5 * b.pick(.6, 1, 1.4))
        if nxt != lift and x < half:
            for z in range(-w + 1, w):
                b.set(x if nxt > lift else x + 1, h + max(lift, nxt), z, b.stair(s, "east" if nxt > lift else "west"))
    base = h + round(2.5 * b.pick(.6, 1, 1.4))
    room = shell(b, -3, base, -3, 3, base + 5, 3, b.aged(s), B.full(s), B.full("dark_oak"))
    b.fill(-3, 0, -3, 3, base - 1, 3, b.aged(s))
    for x in (-3, 3):
        b.fill(x, base + 1, 0, x, base + 2, 0, "air")
    for z in (-3, 3):
        for x in (-1, 1):
            b.set(x, base + 2, z, "air")
    for z in (0, 1, -1):
        room.keep(-2, z), room.keep(2, z)
    furnish(room, ["barrel:pillager_outpost", "chest:village/village_weaponsmith", "lamp"])
    battlement(b, -3, -3, 3, 3, base + 6, s)
    if b.size != "small":
        for x in (-2, 2):
            for z in (-2, 2):
                b.fill(x, base + 6, z, x, base + 8, z, b.fence("dark_oak"))
        gable(b, -2, -2, 2, 2, base + 10, "deepslate_tiles" if not st.hot else st.roof, "dark_oak", "red_terracotta", over=1)
    b.entry = None
    surroundings(b, 2, trees=b.pick(0, 1, 2))
