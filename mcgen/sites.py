"""Towers, castles, wonders and things to look at."""

from __future__ import annotations

import math

from . import blocks as B
from .blocks import OPPOSITE, SIDES, State
from .build import Build
from .kinds import kind
from .parts import (Room, battlement, cone, free, furnish, gable, ground, hip, lamp_post, surroundings, tree,
                    _crown)


# ---------------------------------------------------------------------------
# defence
# ---------------------------------------------------------------------------
def _square_tower(b: Build, x0, z0, x1, z1, high, material: str, floors: int = 4, door: str = "south",
                  crown: bool = True) -> list[Room]:
    """A stone tower with floors, a ladder and a crown that juts out."""
    st, stone = b.style, b.aged(material)
    b.fill(x0, 0, z0, x1, high, z1, stone)
    rooms = []
    for y in range(0, high - 1, floors + 1):
        room_high = min(floors, high - 1 - y)
        if room_high < 2:
            break
        b.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, B.full(st.floor))
        b.fill(x0 + 1, y + 1, z0 + 1, x1 - 1, y + room_high, z1 - 1, "air")
        rooms.append(Room(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1, room_high))
    b.fill(x0 + 1, high, z0 + 1, x1 - 1, high, z1 - 1, B.full(st.floor))
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    lx, lz = x0 + 1, z0 + 1
    for y in range(1, high + 1):
        b.set(lx, y, lz, "ladder[facing=south]")
    for room in rooms:
        room.keep(lx, lz)
        room.keep(lx, lz + 1)
        if room.y > 1:
            for x, z in ((cx, z0), (cx, z1), (x0, cz), (x1, cz)):          # arrow slits
                if (x, z) != (lx, z0):
                    b.set(x, room.y + 1, z, "air")
                    b.set(x, room.y + 2, z, b.slab(material, "top"))
    if crown:
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                    way = "south" if z == z0 - 1 else "north" if z == z1 + 1 else "east" if x == x0 - 1 else "west"
                    b.set(x, high, z, b.stair(material, way, "top"))
        battlement(b, x0 - 1, z0 - 1, x1 + 1, z1 + 1, high + 1, material)
    else:
        battlement(b, x0, z0, x1, z1, high + 1, material)
    if door:
        dx, _, dz = SIDES[door]
        px, pz = (cx, z1 if dz > 0 else z0) if dz else (x1 if dx > 0 else x0, cz)
        b.door(px, 1, pz, OPPOSITE[door])
        for room in rooms[:1]:
            room.keep(px - dx, pz - dz)
            room.keep(px - 2 * dx, pz - 2 * dz)
    return rooms


@kind("watchtower", "defence")
def watchtower(b: Build) -> None:
    st = b.style
    r = b.pick(2, 3, 4)
    high = b.pick(9, 14, 19)
    if b.chance(.45) and not st.hot:       # of wood, on four legs
        r = b.pick(2, 2, 3)
        for x in (-r, r):
            for z in (-r, r):
                b.fill(x, 0, z, x, high + 3, z, b.post())
        for y in range(3, high - 1, 4):
            for i in range(-r + 1, r):
                for s in (-r, r):
                    b.set(i, y, s, b.beam("x"))
                    b.set(s, y, i, b.beam("z"))
        b.fill(-r - 1, high, -r - 1, r + 1, high, r + 1, B.full(st.floor))
        b.ring(-r - 1, -r - 1, r + 1, r + 1, high + 1, high + 1, b.fence())
        b.fill(0, 0, -r + 1, 0, high, -r + 1, b.post())
        for y in range(1, high + 1):
            b.set(0, y, -r + 2, "ladder[facing=south]")
        b.fill(-r + 1, high + 4, -r + 1, r - 1, high + 4, r - 1, "air")
        hip(b, -r, -r, r, r, high + 5, st.roof, st.trim)
        for i in range(-r + 1, r):
            for s in (-r, r):
                b.set(i, high + 4, s, b.beam("x"))
                b.set(s, high + 4, i, b.beam("z"))
        for s in (-r, r):
            b.set(s, high + 4, s, b.post())
            b.set(s, high + 4, -s, b.post())
        b.set(0, high + 4, 0, b.beam("x"))
        b.fill(-r + 1, high + 4, 0, r - 1, high + 4, 0, b.beam("x"))
        b.lamp(0, high + 3, 0, hanging=True)
        b.chest(-r, high + 1, 0, "east", "pillager_outpost")
        b.set(r, high + 1, 0, "bell[attachment=floor,facing=west]")
        b.set(1, high + 1, -r, "target")
        b.entry = (0, r + 1)
    else:
        rooms = _square_tower(b, -r, -r, r, r, high, st.stone)
        furnish(rooms[0], ["chest:pillager_outpost", "barrel:village/village_fletcher", "fletching_table", "logs"])
        for room in rooms[1:]:
            furnish(room, ["bed", "chest:pillager_outpost", "barrel:village/village_fletcher", "target"])
        if b.size != "small":              # a roof on posts over the top
            for x in (-r + 1, r - 1):
                for z in (-r + 1, r - 1):
                    if (x, z) != (-r + 1, -r + 1):
                        b.fill(x, high + 1, z, x, high + 3, z, b.fence())
            b.set(-r, high + 2, -r, b.fence())
            b.set(-r, high + 3, -r, b.fence())
            b.fill(-r, high + 4, -r, r, high + 4, r, B.full(st.floor))
            hip(b, -r, -r, r, r, high + 5, st.roof if not st.flat else st.trim, st.trim)
            b.lamp(0, high + 3, 0, hanging=True)
        for s in (-1, 1):
            b.torch(s, 2, r + 1, "south")
            b.set(s * (r - 1) if r > 2 else s, high - 3, r + 1, State(st.dye + "_wall_banner", (("facing", "south"),)))
        b.entry = (0, r + 1)
    surroundings(b, 3, trees=b.pick(0, 1, 1))


@kind("castle", "defence")
def castle(b: Build) -> None:
    st = b.style
    side = b.pick(16, 21, 25)
    high, tower = b.pick(5, 6, 7), b.pick(8, 10, 12)
    stone, r = b.aged(st.stone), b.pick(1, 2, 2)
    b.fill(0, 0, 0, side, 0, side, [(st.path if B.is_full(st.path) else "gravel", 2), (B.full(st.base), 2),
                                   (st.ground, 3)])
    b.fill(2, 1, 2, side - 2, high + 2, side - 2, "air")
    # walls with a walk behind the battlement
    b.ring(0, 0, side, side, 0, high, stone)
    b.ring(1, 1, side - 1, side - 1, high, high, b.slab(st.floor, "top"))
    battlement(b, 0, 0, side, side, high + 1, st.stone)
    mid = side // 2
    for x, z in ((0, 0), (side, 0), (0, side), (side, side)):
        for y in range(0, tower + 1):
            b.disc(x, z, r + .5, y, y, stone, inner=r - .5 if 0 < y < tower else -1)
            if 0 < y < tower:
                b.disc(x, z, r - .5, y, y, "air")
        ix, iz = (1 if x == 0 else -1), (1 if z == 0 else -1)
        for y in (high + 1, high + 2):      # from the walk into the tower
            b.set(x + ix * (r + 1), y, z + iz, "air")
            b.set(x + ix * r, y, z + iz, "air")
        if st.flat or b.size == "small":
            for i in range(-r - 1, r + 2):
                for j in range(-r - 1, r + 2):
                    if max(abs(i), abs(j)) == r + 1 and abs(i) + abs(j) < 2 * r + 2:
                        b.set(x + i, tower, z + j, b.stair(st.stone, "south" if j == -r - 1 else "north" if j == r + 1
                                                           else "east" if i == -r - 1 else "west", "top"))
                        if (i + j) % 2:
                            b.set(x + i, tower + 1, z + j, B.full(st.stone))
        else:
            cone(b, x, z, r + .3, tower + 1, st.roof, st.trim, rise=1.8)
        b.torch(x + ix * (r + 1), 3, z + iz * (r + 1), "east" if ix > 0 else "west")
    for i in range(3, side - 2, 5):        # slits in the walls
        for x, z in ((i, 0), (0, i), (side, i)):
            b.set(x, 3, z, "air")
            b.set(x, 2, z, "air")
    # the gate
    b.fill(mid - 3, 0, side - 1, mid + 3, high + 3, side + 1, stone)
    b.fill(mid - 1, 1, side - 1, mid + 1, 4, side + 1, "air")
    b.fill(mid - 1, 0, side - 1, mid + 1, 0, side + 1, B.full(st.floor))
    for s in (-1, 1):
        b.set(mid + s, 4, side + 1, b.stair(st.stone, "west" if s < 0 else "east", "top"))
        b.set(mid + 2 * s, 2, side + 2, "air")
        b.torch(mid + 2 * s, 3, side + 2, "south")
        b.set(mid + 2 * s, high + 2, side + 2, State(st.dye + "_wall_banner", (("facing", "south"),)))
    b.fill(mid - 1, 4, side, mid + 1, 4, side, "iron_bars")
    battlement(b, mid - 3, side - 1, mid + 3, side + 1, high + 4, st.stone)
    b.fill(mid - 2, high + 4, side, mid + 2, high + 5, side, "air")
    # the keep
    k = b.pick(3, 4, 5)
    kz = b.pick(6, 7, 8)
    rooms = _square_tower(b, mid - k, kz - k, mid + k, kz + k, b.pick(10, 15, 19), st.accent
                          if st.accent in B.WITH_STAIRS and st.accent not in B.WOODS else st.stone)
    furnish(rooms[0], ["chest:village/village_weaponsmith", "banner", "table", "banner", "oven", "lamp", "stack:" +
                       "stronghold_corridor", "seat"])
    for i, room in enumerate(rooms[1:]):
        furnish(room, ["lamp", "bed" if i else "lectern", "chest:stronghold_library" if i else "shelves", "shelves",
                       "banner", "chest:simple_dungeon", "rug"])
    for s in (-1, 1):
        b.torch(mid + s, 3, kz + k + 1, "south")
    # the yard
    yard = Room(b, 2, 2, side - 2, side - 2, 1, 4)
    for z in range(kz, side):
        yard.keep(mid, z, 1)
    for x in range(mid - k - 1, mid + k + 2):
        for z in range(kz - k - 1, kz + k + 2):
            yard.keep(x, z)
    furnish(yard, ["anvil", "grindstone", "furnace", "stack:pillager_outpost", "hay_block", "hay_block", "target",
                   "smithing_table", "barrel:village/village_armorer", "logs", "chest:village/village_armorer",
                   "crafting_table", "target", "hay_block"])
    ladder_x = side - 1
    for y in range(1, high + 1):
        b.set(ladder_x, y, mid, "ladder[facing=west]")
    for x, z in ((mid - 3, side - 4), (mid + 3, side - 4)):
        if b.empty(x, 1, z) and side > 18:
            lamp_post(b, x, z)
    b.entry = (mid, side + 2)
    surroundings(b, 1, lamps=0)


@kind("gate", "defence")
def gate(b: Build) -> None:
    st = b.style
    r, high, half = b.pick(2, 2, 3), b.pick(7, 9, 12), b.pick(5, 7, 9)
    stone = b.aged(st.stone)
    way = b.pick(1, 2, 2)
    for s in (-1, 1):
        cx = s * (way + r + 1)
        b.fill(cx - r, 0, -r, cx + r, high, r, stone)
        b.fill(cx - r + 1, 1, -r + 1, cx + r - 1, high - 1, r - 1, "air")
        for y in range(1, high + 1):
            b.set(cx, y, -r + 1, "ladder[facing=south]")
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(-r - 1, r + 2):
                if x in (cx - r - 1, cx + r + 1) or z in (-r - 1, r + 1):
                    face = "south" if z == -r - 1 else "north" if z == r + 1 else "east" if x == cx - r - 1 else "west"
                    b.set(x, high, z, b.stair(st.stone, face, "top"))
        battlement(b, cx - r - 1, -r - 1, cx + r + 1, r + 1, high + 1, st.stone)
        b.door(cx, 1, -r, "south")
        b.set(cx, 1, -r + 1, "air")
        b.set(cx, 2, -r + 1, "air")
        for y in range(1, high + 1):
            b.set(cx, y, -r + 1, "air")
            b.set(cx + s * (r - 1), y, 0, State("ladder", (("facing", "west" if s > 0 else "east"),)))
        b.chest(cx, 1, r - 1, "north", "pillager_outpost")
        b.torch(cx, 3, r + 1, "south")
        b.set(cx, high - 2, r + 1, State(st.dye + "_wall_banner", (("facing", "south"),)))
        wall_end = s * (way + 2 * r + 2 + half - 3)           # the wall goes on to both sides
        x0, x1 = sorted((s * (way + 2 * r + 2), wall_end))
        x0, x1 = max(x0, -15), min(x1, 15)
        if x0 <= x1:
            b.fill(x0, 0, -1, x1, high - 4, 1, stone)
            for x in range(x0, x1 + 1):
                for z in (-1, 1):
                    b.set(x, high - 3, z, B.full(st.stone))
                    if x % 2:
                        b.set(x, high - 2, z, b.slab(st.stone))
    b.fill(-way, 0, -r, way, 0, r, st.path)
    b.fill(-way, high - 3, -r + 1, way, high - 2, r - 1, stone)
    for z in (-r + 1, r - 1):
        for x in range(-way, way + 1):
            b.set(x, high - 1, z, B.full(st.stone))
            if x % 2 == 0:
                b.set(x, high, z, b.slab(st.stone))
    for s in (-1, 1):
        for z in range(-r + 1, r):
            b.set(s * way, high - 4, z, b.stair(st.stone, "west" if s < 0 else "east", "top"))
    for x in range(-way, way + 1):         # the portcullis, drawn up
        b.set(x, high - 4, 0, "iron_bars")
        b.set(x, high - 5, 0, "iron_bars")
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=2)


@kind("prison", "defence")
def prison(b: Build) -> None:
    st = b.style
    n = b.pick(1, 2, 3)
    w, d, high = 4 * n + 4, 10, 4
    stone = b.aged(st.stone)
    b.fill(0, 0, 0, w, high + 1, d, stone)
    b.fill(1, 1, 1, w - 1, high, d - 1, "air")
    for i in range(n):                     # cells on both sides of a passage
        x0 = 4 + 4 * i
        for z0, z1, front, way in ((1, 3, 4, "south"), (7, 9, 6, "north")):
            b.fill(x0, 1, z0, x0, high, z1, stone)
            for x in range(x0, x0 + 4):
                b.fill(x, 1, front, x, high, front, "iron_bars" if x % 4 else stone)
            b.set(x0 + 2, 1, front, State("iron_door", (("facing", way), ("half", "lower"), ("hinge", "left"))))
            b.set(x0 + 2, 2, front, State("iron_door", (("facing", way), ("half", "upper"), ("hinge", "left"))))
            back = z0 if way == "south" else z1
            b.set(x0 + 1, 1, back, b.rng.choice(("hay_block", "cobweb", "gray_carpet", "cauldron")))
            b.set(x0 + 3, 1, back, b.rng.choice(("bone_block", "gray_carpet", "cobweb")))
            b.set(x0 + 2, 3, 0 if way == "south" else d, "iron_bars")
            b.set(x0, 2, front + SIDES[way][2], State("lever", (("face", "wall"), ("facing", way))))
    b.set(2, 1, 1, "lectern[facing=south]")
    b.chest(1, 1, 2, "east", "pillager_outpost")
    b.set(1, 1, 8, "barrel[facing=up]")
    b.set(1, 1, 9, "anvil[facing=west]")
    b.set(3, 1, 9, b.stair(st.floor, "south"))
    for x in range(2, w, 4):
        b.lamp(x, high, 5, hanging=True)
    battlement(b, 0, 0, w, d, high + 2, st.stone)
    b.door(2, 1, d)
    b.torch(1, 2, d + 1, "south")
    b.torch(3, 2, d + 1, "south")
    b.entry = (2, d + 1)
    surroundings(b, 2)


# ---------------------------------------------------------------------------
# wonders
# ---------------------------------------------------------------------------
def _round_rooms(b: Build, r: float, high: int, step: int, body, floor: str) -> list[Room]:
    """A round tower with floors and a ladder on the west side."""
    b.disc(0, 0, r, 0, high, body)
    rooms = []
    q = int((r - .5) * .7)
    for y in range(0, high - 1, step):
        b.disc(0, 0, r - 1, y, y, floor)
        top = min(y + step - 1, high)
        b.disc(0, 0, r - 1, y + 1, top, "air")
        rooms.append(Room(b, -q, -q, q, q, y + 1, top - y))
    x = -int(r - .7)
    while not b.empty(x, 1, 0):
        x += 1
    for y in range(1, rooms[-1].y):
        b.set(x, y, 0, "ladder[facing=east]")
        b.set(x - 1, y, 0, b.mix(body) if not B.is_full(b.get(x - 1, y, 0).name) else b.get(x - 1, y, 0))
    for room in rooms:
        room.keep(x, 0)
        room.keep(x + 1, 0)
        room.keep(x + 2, 0)
    return rooms


@kind("wizard_tower", "wonders")
def wizard_tower(b: Build) -> None:
    st = b.style
    r = b.pick(3, 4, 5)
    high = b.pick(10, 15, 17)
    body = b.aged(st.stone)
    rooms = _round_rooms(b, r, high, 5, body, B.full(st.floor))
    # the top storey is wider and rests on brackets
    y0 = high + 1
    wide = r + 1
    b.disc(0, 0, wide, high, high, b.aged(st.accent))
    for room in rooms[-1:]:
        x = min(p[0] for p in room.taken)
        for y in range(room.y, high + 1):
            b.set(x, y, 0, "ladder[facing=east]")
            if y == high or not B.is_full(b.get(x - 1, y, 0).name):
                b.set(x - 1, y, 0, b.mix(body))
    b.disc(0, 0, wide, y0, y0 + 3, st.wall, inner=wide - 1)
    b.disc(0, 0, wide - 1, y0, y0 + 3, "air")
    pane = b.rng.choice(("purple", "blue", "magenta", "cyan")) + "_stained_glass_pane"
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in (y0 + 1, y0 + 2):
            b.set(dx * wide, y, dz * wide, pane)
        for room in rooms[1:]:
            if dx != -1:
                b.set(dx * r, room.y + 1, dz * r, pane)
    q = int((wide - .5) * .7)
    study = Room(b, -q, -q, q, q, y0, 4)
    study.taken |= rooms[-1].taken
    b.set(0, y0, 0, "enchanting_table")
    study.keep(0, 0)
    furnish(study, ["shelf", "shelf", "brewing_stand", "shelf", "chest:stronghold_library", "lectern", "shelf",
                    "amethyst_block", "shelf", "plant:warped_fungus"])
    cone(b, 0, 0, wide, y0 + 4, st.roof if not st.flat else "purpur_block", st.trim, rise=b.pick(1.5, 1.4, 1.15))
    furnish(rooms[0], ["table", "chest:simple_dungeon", "oven", "barrel:" + "village/village_temple", "banner"])
    for room in rooms[1:]:
        furnish(room, ["bed:purple", "shelf", "chest:stronghold_library", "shelf", "tank", "brewing_stand", "shelf"])
    for y in (1, 2, 3):
        b.set(0, y, r, "air")
    b.door(0, 1, r)
    b.set(0, 3, r, b.mix(body))
    # crystals that float around it
    for i in range(b.pick(2, 3, 4)):
        a = 2 * math.pi * i / b.pick(2, 3, 4) + 1
        x, z, y = round(math.cos(a) * (r + 3)), round(math.sin(a) * (r + 3)), high - 4 + 2 * (i % 3)
        gem = b.rng.choice(("amethyst_block", "purpur_block", "sea_lantern"))
        b.set(x, y, z, gem)
        b.set(x, y + 1, z, "amethyst_cluster[facing=up]")
        b.set(x, y - 1, z, "amethyst_cluster[facing=down]")
    b.torch(-1, 2, r + 1, "south")
    b.torch(1, 2, r + 1, "south")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1)


@kind("lighthouse", "wonders", ("beach", "snowy", "mountains", "plains", "mushroom"))
def lighthouse(b: Build) -> None:
    st = b.style
    r = b.pick(3, 4, 5)
    high = b.pick(12, 17, 21)
    stripe = b.rng.choice((st.dye, "red", "blue", "black"))
    for y in range(0, high + 1):
        rr = r + .3 - 1.5 * y / high
        body = b.aged(st.stone) if y < 2 else (stripe if (y - 2) // 4 % 2 else "white") + "_concrete"
        b.disc(0, 0, rr, y, y, body)
        if y:
            b.disc(0, 0, rr - 1, y, y, "air")
    for y in range(1, high + 1):
        b.set(0, y, 0, B.full(st.floor) if y < high else "air")
        b.set(0, y, 1, "ladder[facing=south]")
    b.set(0, high, 0, B.full(st.floor))
    b.disc(0, 0, r, high, high, B.full(st.trim))
    b.set(0, high, 1, "ladder[facing=south]")
    b.set(0, high + 1, 1, "air")
    b.disc(0, 0, r, high + 1, high + 1, b.fence(), inner=r - 1)
    for dx in (-1, 1):                     # the lantern room
        for dz in (-1, 1):
            b.fill(2 * dx if r > 3 else dx, high + 1, 2 * dz if r > 3 else dz, 2 * dx if r > 3 else dx, high + 3,
                   2 * dz if r > 3 else dz, "iron_bars")
    b.fill(0, high + 1, 0, 0, high + 1, 0, B.full(st.trim))
    b.set(0, high + 2, 0, "sea_lantern")
    b.set(0, high + 3, 0, "sea_lantern" if not st.hot else "shroomlight")
    k = 2 if r > 3 else 1
    b.fill(-k, high + 4, -k, k, high + 4, k, stripe + "_concrete")
    hip(b, -k, -k, k, k, high + 5, st.trim, st.trim, over=1)
    for y in range(4, high - 1, 4):
        b.set(0, y, round(r + .3 - 1.5 * y / high), st.glass)
    b.set(0, 1, r, "air")
    b.set(0, 2, r, "air")
    b.door(0, 1, r)
    b.chest(1, 1, 0, "south", "shipwreck_supply")
    b.barrel(-1, 1, 0, "up", "village/village_fisher")
    b.entry = (0, r + 1)
    surroundings(b, 3)


@kind("tree_house", "wonders", ("jungle", "forest", "dark_forest", "birch_forest", "taiga", "pale_garden", "cherry",
                                "mangrove", "crimson_forest", "warped_forest"))
def tree_house(b: Build) -> None:
    st = b.style
    trunk = st.tree[0] if st.tree[0] in B.WOODS else st.post
    crown = st.tree[1] if st.tree[1] in B.WOODS else "oak"
    leaf = B.leaves(crown)
    high = b.pick(8, 11, 14)
    r = b.pick(3, 4, 5)
    ground(b, -r - 3, -r - 3, r + 3, r + 3)
    b.fill(-1, 0, -1, 1, high + 5, 1, b.post("y", trunk))
    for x, z in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 1), (-2, -1)):       # roots
        for y in range(0, b.rng.randint(1, 3)):
            b.set(x, y, z, b.post("y", trunk))
    # the platform and the hut around the trunk
    b.disc(0, 0, r + .5, high, high, B.full(st.floor), keep=True)
    b.disc(0, 0, r + .5, high + 1, high + 1, b.fence(), inner=r - .4)
    k = r - 1
    for i in (-k, k):
        for j in (-k, k):
            b.fill(i, high + 1, j, i, high + 3, j, b.post("y", trunk))
    for i in range(-k + 1, k):
        for y in (high + 1, high + 2, high + 3):
            for x, z in ((i, -k), (i, k), (-k, i), (k, i)):
                b.set(x, y, z, st.glass if y == high + 2 and i % 2 == 0 else B.full(st.floor))
    b.fill(-k + 1, high + 1, -k + 1, k - 1, high + 3, k - 1, "air", keep=True)
    b.door(1 if k > 2 else 0, high + 1, k)
    if k <= 2:
        b.set(0, high + 1, k - 1, b.post("y", trunk))
    room = Room(b, -k + 1, -k + 1, k - 1, k - 1, high + 1, 3)
    room.keep(1, k - 1)
    furnish(room, ["bed", "chest:village/village_plains_house", "crafting_table", "shelf", "plant"])
    # branches and leaves above
    top = high + 5
    for x, y, z, s in ((0, top + 2, 0, r), (r - 1, top, r - 2, r - 1), (-r + 1, top + 1, 1, r - 1),
                       (1, top + 1, -r + 1, r - 1), (-2, top, r - 1, r - 1)):
        for dy in range(-1, 3):
            _crown(b, x, y + dy, z, max(1, s - max(0, dy)), leaf, .6)
    b.fill(-k, high + 4, -k, k, high + 4, k, leaf, keep=True)
    # a rope ladder down the back of the trunk
    b.set(0, high, 2, "air")
    for y in range(1, high + 1):
        b.set(0, y, 1, b.post("y", trunk))
        b.set(0, y, 2, "ladder[facing=south]")
    b.set(0, 0, 2, st.ground)
    for x, z in ((r, 0), (-r, 0), (0, -r)):
        if B.is_full(b.get(x, high, z).name) and b.empty(x, high - 1, z):
            b.lamp(x, high - 1, z, hanging=True)
    b.entry = None


@kind("pagoda", "wonders", ("cherry", "jungle", "mountains", "swamp", "birch_forest", "warped_forest"))
def pagoda(b: Build) -> None:
    st = b.style
    tiers = b.pick(2, 3, 4)
    r = b.pick(4, 5, 6)
    b.fill(-r - 2, 0, -r - 2, r + 2, 0, r + 2, b.aged(st.base))
    b.ring(-r - 2, -r - 2, r + 2, r + 2, 1, 1, b.slab(st.base))
    b.fill(-r - 1, 1, -r - 1, r + 1, 1, r + 1, B.full(st.floor))
    y, rooms = 1, []
    for tier in range(tiers):
        k = r - tier
        high = 4 if tier == 0 else 3
        b.fill(-k, y, -k, k, y, k, B.full(st.floor))
        b.fill(-k, y + 1, -k, k, y + high, k, "air")
        for x in (-k, k):
            for z in (-k, k):
                b.fill(x, y + 1, z, x, y + high, z, b.post())
        for i in range(-k + 1, k):
            for y1 in range(y + 1, y + high + 1):
                screen = abs(i) % 3 == 1 and y1 < y + high
                block = "white_stained_glass_pane" if screen else b.beam() if abs(i) % 3 == 2 else st.wall
                for x, z in ((i, -k), (i, k), (-k, i), (k, i)):
                    b.set(x, y1, z, block)
        rooms.append(Room(b, -k + 1, -k + 1, k - 1, k - 1, y + 1, high))
        # an eave that curls up at the corners
        e, top = k + 2, y + high + 1
        for i in range(-e, e + 1):
            for x, z, way in ((i, -e, "south"), (i, e, "north"), (-e, i, "east"), (e, i, "west")):
                b.set(x, top, z, b.slab(st.trim, "top") if abs(i) == e else b.stair(st.trim, way))
        for x in (-e, e):
            for z in (-e, e):
                b.set(x, top + 1, z, b.slab(st.trim))
                b.lamp(x, top - 1, z, hanging=True)
        for i in range(-e + 1, e):
            for x, z, way in ((i, -e + 1, "south"), (i, e - 1, "north"), (-e + 1, i, "east"), (e - 1, i, "west")):
                b.set(x, top, z, b.slab(st.roof, "top"))
                if abs(i) < e:
                    b.set(x, top + 1, z, b.stair(st.roof, way))
        b.fill(-k, top, -k, k, top + 1, k, B.full(st.floor), keep=True)
        b.fill(-k, top + 1, -k, k, top + 1, k, B.full(st.roof))
        y = top + 1
    k = r - tiers + 1
    top = hip(b, -k + 1, -k + 1, k - 1, k - 1, y + 1, st.roof, st.trim, over=1, steep=True)
    b.set(0, top + 1, 0, "end_rod[facing=up]")
    for i, (low, up) in enumerate(zip(rooms, rooms[1:])):
        x, z = up.x0, up.z0                # a pole with a ladder in the corner of the upper storey
        for yy in range(low.y, up.y):
            b.set(x, yy, z, "ladder[facing=south]")
            if not B.is_full(b.get(x, yy, z - 1).name):
                b.set(x, yy, z - 1, b.beam())
        for room in (low, up):
            room.keep(x, z)
            room.keep(x, z + 1)
            room.keep(x, z - 1)
    rooms[0].keep(0, r - 1)
    b.door(0, 2, r)
    furnish(rooms[0], ["lamp", "table", "banner", "plant:bamboo", "chest:village/village_temple", "plant:cherry_sapling",
                       "seat", "pots", "banner"])
    for room in rooms[1:]:
        furnish(room, ["lamp", "bed", "chest:village/village_temple", "shelf", "plant:azalea_bush", "rug"])
    b.set(0, 1, r + 2, b.stair(st.base, "north"))
    b.set(0, 1, r + 1, B.full(st.floor))
    b.entry = (0, r + 3)
    surroundings(b, 2, lamps=0)


@kind("pyramid", "wonders", ("desert", "badlands", "jungle", "savanna", "end", "nether_wastes"))
def pyramid(b: Build) -> None:
    st = b.style
    r = b.pick(8, 11, 14)
    stone = b.aged(st.stone)
    for i in range(r + 1):
        k = r - i
        b.fill(-k, i, -k, k, i, k, stone)
        if i % 4 == 3 and k:
            b.ring(-k, -k, k, k, i, i, B.full(st.accent))
    b.set(0, r, 0, "gold_block")
    # a passage to the burial chamber
    q = r // 2 - 1
    b.fill(-q, 1, -q, q, 4, q, "air")
    b.fill(-q, 0, -q, q, 0, q, [(B.full(st.accent), 2), (B.full(st.stone), 1)])
    b.fill(-1, 1, q, 1, 3, r, "air")
    b.fill(-1, 0, q, 1, 0, r, B.full(st.accent))
    b.fill(-2, 0, r - 2, -2, 4, r, stone)
    b.fill(2, 0, r - 2, 2, 4, r, stone)
    b.fill(-2, 4, r - 3, 2, 4, r, B.full(st.accent))
    b.set(-1, 3, r, b.stair(st.stone, "west", "top"))
    b.set(1, 3, r, b.stair(st.stone, "east", "top"))
    for x in (-2, 2):
        b.set(x, 5, r, b.slab(st.stone))
        b.torch(x, 2, r + 1, "south")
    for x in (-q, q):
        for z in (-q, q):
            b.fill(x, 1, z, x, 4, z, "chiseled_" + st.stone if st.stone in ("sandstone", "red_sandstone") else
                   b.beam())
    b.fill(-1, 1, -q + 1, 1, 1, -q + 1, b.slab(st.accent))
    b.set(0, 1, -q + 1, "gold_block")
    b.set(0, 2, -q + 1, "decorated_pot[facing=south]")
    b.chest(-1, 1, -q, "south", "desert_pyramid")
    b.chest(1, 1, -q, "south", "desert_pyramid")
    for x in (-q + 1, q - 1):
        b.set(x, 1, -q, "decorated_pot[facing=south]")
        b.torch(-q if x < 0 else q, 3, 0, "east" if x < 0 else "west")
    if b.cellar or b.size == "large":      # a trapped vault under the floor
        b.fill(-3, -7, -3, 3, -1, 3, stone)
        b.fill(-2, -6, -2, 2, -1, 2, "air")
        b.fill(-1, -7, -1, 1, -7, 1, "tnt")
        b.fill(-1, -6, -1, 1, -6, 1, B.full(st.accent))
        b.fill(-2, -6, -2, 2, -6, 2, B.full(st.accent), keep=True)
        b.fill(-1, 0, -1, 1, 0, 1, B.full(st.accent))
        b.set(0, 0, 0, "blue_terracotta")
        for y in range(-5, 0):
            b.set(-2, y, 0, "ladder[facing=east]")
        b.set(-2, 0, 0, State(st.floor + "_trapdoor", (("facing", "east"), ("half", "top"), ("open", "false"))))
        b.set(0, -5, 0, "stone_pressure_plate")
        for x, z, way in ((0, -2, "south"), (0, 2, "north"), (2, 0, "west")):
            b.chest(x, -5, z, way, "desert_pyramid")
    b.entry = (0, r + 1)
    surroundings(b, 1, lamps=0)


@kind("temple", "wonders")
def temple(b: Build) -> None:
    """Columns, a stair all around and a statue inside."""
    st = b.style
    w, d = b.pick((10, 12), (12, 16), (16, 20))
    high = b.pick(5, 6, 8)
    marble = b.rng.choice(("quartz_block", "polished_diorite", st.stone))
    pillar = "quartz_pillar[axis=y]" if marble == "quartz_block" else B.full(marble)
    for i in range(2):
        b.fill(-2 + i, i, -2 + i, w + 2 - i, i, d + 2 - i, B.full(marble))
    for x in range(-1, w + 2):
        for z in range(-1, d + 2):
            if x in (-1, w + 1) or z in (-1, d + 1):
                way = "south" if z == -1 else "north" if z == d + 1 else "east" if x == -1 else "west"
                b.set(x, 1, z, b.stair(marble, way))
    b.fill(0, 2, 0, w, 1 + high, d, "air")
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            if (x in (0, w) and z % 4 == 0) or (z in (0, d) and x % (4 if w % 4 == 0 else w // 2) == 0 and x != w // 2) \
                    or (x in (0, w) and z in (0, d)):
                b.fill(x, 2, z, x, 1 + high, z, pillar)
                for side, (dx, _, dz) in SIDES.items():
                    if b.empty(x + dx, 2, z + dz) and 0 <= x + dx <= w and 0 <= z + dz <= d:
                        b.set(x + dx, 1 + high, z + dz, b.stair(marble, OPPOSITE[side], "top"), keep=True)
    b.fill(0, high + 2, 0, w, high + 2, d, B.full(marble))
    gable(b, 0, 0, w, d, high + 3, marble if st.flat else st.roof, marble, B.full(marble), along="z")
    mid = w // 2
    b.fill(mid - 1, 2, 2, mid + 1, 2, 4, B.full(st.accent))
    b.set(mid, 3, 3, "gold_block" if b.chance(.4) else "lapis_block")
    b.set(mid, 4, 3, "beacon" if b.chance(.25) else "amethyst_cluster[facing=up]")
    b.chest(mid - 1, 3, 2, "south", "simple_dungeon")
    b.chest(mid + 1, 3, 2, "south", "village/village_temple")
    for z in range(3, d - 1, 4):
        for x in (2, w - 2):
            b.set(x, 2, z, "soul_campfire[lit=true]" if st.light == "soul_lantern" else "campfire[lit=true]")
    for z in range(5, d + 1):
        b.set(mid, 2, z, st.dye + "_carpet")
    b.entry = (mid, d + 3)
    surroundings(b, 2, lamps=2)


# ---------------------------------------------------------------------------
# scenery
# ---------------------------------------------------------------------------
@kind("well", "scenery")
def well(b: Build) -> None:
    st = b.style
    r = b.pick(1, 2, 2)
    deep = b.pick(3, 5, 7)
    stone = b.aged(st.stone)
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, [(B.full(st.base), 2), (st.path, 1)])
    b.fill(-r, -deep, -r, r, 0, r, stone)
    b.fill(-r + 1, -deep + 1, -r + 1, r - 1, 0, r - 1, "lava" if st.hot else "water")
    b.ring(-r, -r, r, r, 1, 1, stone)
    b.fill(-r + 1, 1, -r + 1, r - 1, 4, r - 1, "air")
    for i in range(-r + 1, r):
        if r > 1:
            for x, z, way in ((i, -r, "north"), (i, r, "south"), (-r, i, "west"), (r, i, "east")):
                b.set(x, 1, z, b.stair(st.stone, OPPOSITE[way]))
    for x in (-r, r):
        for z in (-r, r):
            b.fill(x, 2, z, x, 4, z, b.fence() if r == 1 else b.post())
    b.fill(-r, 5, -r, r, 5, r, B.full(st.floor))
    if st.flat:
        b.ring(-r - 1, -r - 1, r + 1, r + 1, 5, 5, b.slab(st.trim, "top"))
        b.fill(-r, 6, -r, r, 6, r, b.slab(st.trim))
    else:
        hip(b, -r, -r, r, r, 6, st.roof, st.trim)
    b.set(0, 4, 0, "chain[axis=y]")
    b.set(0, 3, 0, "chain[axis=y]")
    b.set(0, 2, 0, "cauldron" if st.hot else "lantern[hanging=true]")
    b.set(r + 1, 1, r + 1, "barrel[facing=up]")
    b.set(-r - 1, 1, r + 1, "potted_" + b.rng.choice(("fern", "poppy", "azalea_bush")))
    b.entry = None
    surroundings(b, 3, trees=b.pick(0, 1, 1))


@kind("fountain", "scenery")
def fountain(b: Build) -> None:
    st = b.style
    r = b.pick(4, 6, 8)
    liquid = "lava" if st.hot else "water"
    stone = B.full(st.stone)
    b.disc(0, 0, r + 2, 0, 0, [(B.full(st.base), 2), (stone, 2), (st.path if B.is_full(st.path) else stone, 1)])
    b.disc(0, 0, r, 1, 1, stone)
    b.disc(0, 0, r - 1, 1, 1, liquid)
    for x, _, z in [p for p in list(b.cells) if p[1] == 1 and b.get(*p).name == stone]:
        if (x + z) % 2 == 0 and b.size != "small":
            b.set(x, 2, z, b.slab(st.stone))
    tiers = b.pick(1, 2, 3)
    y = 1
    for t in range(tiers):
        k = (r - 1) * (tiers - t) / (tiers + 1)
        b.fill(0, y, 0, 0, y + 3, 0, stone)
        for dx, dz, way in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            b.set(dx, y + 2, dz, b.stair(st.stone, way, "top"), keep=True)
            b.set(dx, y, dz, stone if t == 0 else b.get(dx, y, dz))
        b.disc(0, 0, max(1, k), y + 3, y + 3, stone)
        if k > 1.6:
            b.disc(0, 0, k, y + 4, y + 4, b.slab(st.stone), inner=k - 1)
            b.disc(0, 0, k - 1, y + 4, y + 4, liquid)
        y += 3
    b.set(0, y + 1, 0, stone)
    b.set(0, y + 2, 0, "sea_lantern" if not st.hot else "shroomlight")
    b.set(0, y + 3, 0, liquid)
    for x, z in ((r + 1, 0), (-r - 1, 0), (0, r + 1), (0, -r - 1)):
        way = "west" if x > 0 else "east" if x else "north" if z > 0 else "south"
        b.set(x, 1, z, b.stair(st.floor, OPPOSITE[way]))
    k = round((r + 1) * .72)
    for x in (-k, k):
        for z in (-k, k):
            if b.empty(x, 1, z):
                b.set(x, 0, z, stone)
                lamp_post(b, x, z)
    b.entry = None
    surroundings(b, 2)


@kind("statue", "scenery")
def statue(b: Build) -> None:
    st = b.style
    who = b.rng.choice(("knight", "creeper", "golem", "enderman", "cat"))
    big = b.size == "large"
    stone = b.aged(st.stone)
    rest = b.rng.choice((stone, stone, "cut_copper", "oxidized_cut_copper", "polished_diorite"))
    r = b.pick(3, 4, 6)
    b.fill(-r, 0, -r, r, 0, r, B.full(st.base))
    b.fill(-r + 1, 1, -r + 1, r - 1, 1, r - 1, B.full(st.stone))
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if x in (-r, r) or z in (-r, r):
                way = "south" if z == -r else "north" if z == r else "east" if x == -r else "west"
                b.set(x, 1, z, b.stair(st.stone, way))
    b.fill(-r + 2, 2, -r + 2, r - 2, 2, r - 2, B.full(st.accent) if st.accent not in B.WOODS else B.full(st.stone))
    solid: list[tuple] = []

    def box(x0, y0, z0, x1, y1, z1, block=None):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    solid.append((x, y, z, block))
    dark = "black_concrete"
    if who == "knight":
        box(-1, 0, 0, -1, 3, 0), box(1, 0, 0, 1, 3, 0), box(-1, 3, 0, 1, 6, 0)
        box(-2, 4, 0, -2, 6, 0), box(2, 5, 0, 2, 6, 0), box(-1, 7, 0, 1, 9, 1), box(-1, 7, -1, 1, 9, -1)
        box(2, 5, 1, 2, 5, 2), box(2, 2, 2, 2, 2, 2, "iron_block"), box(2, 3, 2, 2, 8, 2, "iron_block")
        box(-2, 3, 1, -2, 6, 1, st.dye + "_concrete"), box(-1, 8, 2, -1, 8, 2), box(1, 8, 1, 1, 8, 1, dark)
        box(-1, 8, 1, -1, 8, 1, dark)
        solid[:] = [s for s in solid if s[:3] != (-1, 8, 2)]
        box(0, 10, -1, 0, 10, 1, st.dye + "_concrete")
    elif who == "creeper":
        box(-1, 0, 1, 1, 1, 2), box(-1, 0, -2, 1, 1, -1), box(-1, 2, 0, 1, 5, 0), box(-1, 2, -1, 1, 2, 1)
        box(-2, 6, -2, 2, 9, 1)
        for x, y in ((-1, 8), (1, 8), (0, 7), (-1, 6), (1, 6), (0, 6)):
            box(x, y, 1, x, y, 1, dark)
    elif who == "golem":
        box(-1, 0, 0, -1, 2, 0), box(1, 0, 0, 1, 2, 0), box(-1, 3, 0, 1, 4, 0), box(-2, 5, -1, 2, 8, 1)
        box(-3, 2, 0, -3, 8, 0), box(3, 2, 0, 3, 8, 0), box(-1, 9, 0, 1, 11, 2), box(0, 9, 3, 0, 9, 3)
        box(-1, 10, 2, -1, 10, 2, "red_concrete"), box(1, 10, 2, 1, 10, 2, "red_concrete")
        box(-2, 5, 1, -2, 7, 1, "moss_block")
    elif who == "enderman":
        box(-1, 0, 0, -1, 6, 0, dark), box(1, 0, 0, 1, 6, 0, dark), box(-1, 7, 0, 1, 10, 0, dark)
        box(-2, 4, 0, -2, 10, 0, dark), box(2, 4, 0, 2, 10, 0, dark), box(-1, 11, -1, 1, 13, 1, dark)
        box(-1, 12, 1, -1, 12, 1, "magenta_concrete"), box(1, 12, 1, 1, 12, 1, "magenta_concrete")
        box(-1, 5, 1, 1, 6, 2, st.ground if B.is_full(st.ground) and st.ground not in B.FALLING else "dirt")
        box(-2, 5, 1, -2, 5, 1, dark), box(2, 5, 1, 2, 5, 1, dark)
    else:                                  # a cat that sits
        box(-1, 0, -2, 1, 2, 0), box(-1, 0, 1, -1, 3, 1), box(1, 0, 1, 1, 3, 1), box(-1, 3, -1, 1, 4, 1)
        box(-2, 5, -1, 2, 7, 2), box(-2, 8, 0, -2, 8, 0), box(2, 8, 0, 2, 8, 0), box(0, 5, 3, 0, 5, 3, "pink_concrete")
        box(-1, 6, 2, -1, 6, 2, "emerald_block"), box(1, 6, 2, 1, 6, 2, "emerald_block")
        box(2, 0, -2, 3, 0, -2), box(3, 0, -1, 3, 0, 1)
    scale = 2 if big and who in ("cat", "creeper", "knight") else 1
    for x, y, z, block in solid:
        for i in range(scale):
            for j in range(scale):
                for k in range(scale):
                    b.set(x * scale + i, 3 + y * scale + j, z * scale + k, block or b.mix(rest))
    for x, z in ((-r + 1, r - 1), (r - 1, r - 1), (-r + 1, -r + 1), (r - 1, -r + 1)):
        if b.empty(x, 2, z) and r > 3:
            b.lamp(x, 2, z)
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@kind("bridge", "scenery")
def bridge(b: Build) -> None:
    st = b.style
    half = b.pick(7, 11, 15)
    wide = b.pick(1, 2, 2)
    rise = b.pick(3, 4, 5)
    stone = b.aged(st.stone)
    level = lambda x: rise * (1 - (x / (half + .5)) ** 2)  # noqa: E731
    for x in range(-half, half + 1):
        y = level(x)
        whole, part = int(y), y - int(y)
        for z in range(-wide - 1, wide + 2):
            rail = abs(z) == wide + 1
            stuff = stone if rail else B.full(st.floor)
            b.set(x, whole, z, b.mix(stuff))
            if part >= .5 and not rail:
                b.set(x, whole + 1, z, b.slab(st.floor))
            if rail:
                b.set(x, whole + 1, z, b.mix(stone) if part >= .5 or abs(x) % 5 == 0 else b.fence(st.stone))
                if part >= .5:
                    b.set(x, whole + 2, z, b.fence(st.stone))
            under = -4
            span = half * 2 / (3 if b.size == "large" else 2)
            place = (x + half) % span
            hole = math.sqrt(max(0, 1 - ((place - span / 2) / (span / 2 - 1.2)) ** 2)) if \
                abs(place - span / 2) < span / 2 - 1.2 else 0
            low = under + round(hole * (whole - under - 1)) if hole else under
            for yy in range(low, whole):
                b.set(x, yy, z, b.mix(stone))
    for x in (-half, 0, half):
        for z in (-wide - 1, wide + 1):
            y = max(p[1] for p in b.cells if p[0] == x and p[2] == z)
            b.set(x, y, z, B.full(st.stone))
            b.lamp(x, y + 1, z)
    b.entry = None


@kind("ship", "scenery", ("beach",))
def ship(b: Build) -> None:
    st = b.style
    long = b.pick(15, 22, 28)
    beam = b.pick(2, 3, 4)
    deck = b.pick(1, 2, 3)
    keel = -2
    half = long / 2
    wood, dark = B.full(st.floor), B.full(st.trim if st.trim in B.WOODS else "dark_oak")

    def width(z, y):
        t = (z - half) / half                    # -1 stern, 1 bow
        shape = 1 - max(0, t) ** 2.2 if t > 0 else 1 - .35 * t * t
        return beam * shape * (.55 + .45 * (y - keel) / max(1, deck - keel)) + .3
    for z in range(0, long + 1):
        lift = 1 if z > long - 4 or z < 5 else 0
        for y in range(keel, deck + 2 + lift):
            w = int(width(z, min(y, deck)))
            if w < 0 or (z == long and y < deck):
                continue
            for x in range(-w, w + 1):
                shell = abs(x) == w or y == keel or z == 0
                if y > deck:
                    if shell and (abs(x) == w or z == 0):
                        b.set(x, y, z, b.fence() if y == deck + 1 + lift and not lift else dark)
                elif y == deck:
                    b.set(x, y, z, dark if abs(x) == w else wood)
                else:
                    b.set(x, y, z, (dark if y % 2 else wood) if shell else "air")
    for z in range(0, long + 1):                           # close the hull where it narrows
        for y in range(keel, deck):
            for x in range(-beam - 1, beam + 2):
                if (x, y, z) in b.cells and b.empty(x, y, z):
                    for side in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, -1, 0)):
                        if (x + side[0], y + side[1], z + side[2]) not in b.cells:
                            b.set(x, y, z, wood)
                            break
    # the cabin at the stern
    k = beam - 1
    if b.size != "small":
        b.fill(-k, deck + 1, 1, k, deck + 3, 5, "air")
        b.ring(-k, 1, k, 5, deck + 1, deck + 3, wood)
        b.fill(-k, deck + 4, 1, k, deck + 4, 5, dark)
        b.ring(-k, 1, k, 5, deck + 5, deck + 5, b.fence())
        b.door(0, deck + 1, 5)
        for x in (-k, k):
            b.set(x, deck + 2, 3, st.glass)
        b.set(0, deck + 2, 1, st.glass)
        cabin = Room(b, -k + 1, 2, k - 1, 4, deck + 1, 3)
        cabin.keep(0, 4)
        cabin.keep(0, 3)
        furnish(cabin, ["bed", "chest:shipwreck_map", "cartography_table"])
        b.lamp(0, deck + 3, 3, hanging=True)
        b.lamp(0, deck + 5, 3)
        b.set(k, deck + 5, 5, "air")
        for y in range(deck + 1, deck + 5):
            b.set(k, y, 6, "ladder[facing=south]")
        b.set(k, deck + 5, 5, "air")
    # masts and sails, filled by a wind from the stern
    masts = {"small": [8], "medium": [10, 16], "large": [11, 20]}[b.size]
    tall = b.pick(10, 14, 19)
    cloth = b.rng.choice(("white", "white", st.dye2, st.dye))
    for i, z in enumerate(masts):
        top = deck + tall - 3 * i
        b.fill(0, keel + 1, z, 0, top, z, b.post())
        w = beam + 1
        low = deck + 4
        while low + 3 <= top:
            high = min(low + b.pick(4, 5, 5), top - 1)
            for x in range(-w, w + 1):
                b.set(x, high, z, b.beam("x") if x else b.post())
                for y in range(low, high):
                    belly = 2 if low < y < high - 1 and abs(x) < w else 1
                    b.set(x, y, z + belly, (st.dye if abs(x) == 0 and i == 0 else cloth) + "_wool")
            low, w = high + 1, max(1, w - 1)
        b.set(0, top + 1, z, st.dye + "_banner[rotation=0]")
    for i in range(1, 4):                                  # the bowsprit
        if long + i <= 31:
            b.set(0, deck + 1 + i // 2, long + i, b.post("z"))
    # goods on the deck and below it
    b.set(1, deck, masts[0] + 2, State(st.floor + "_trapdoor", (("facing", "east"), ("half", "top"), ("open", "false"))))
    for y in range(keel + 1, deck):
        if deck - keel > 2:
            b.set(1, y, masts[0] + 2, "ladder[facing=east]")
            b.set(0, y, masts[0] + 2, b.post())
    b.chest(-1, keel + 1, masts[0], "south", "shipwreck_treasure")
    b.barrel(-1, keel + 1, masts[0] + 1, "up", "shipwreck_supply")
    b.barrel(-1, deck + 1, masts[0] - 1, "up", "shipwreck_supply")
    b.set(1, deck + 1, masts[0] - 1, "barrel[facing=up]")
    b.entry = None


@kind("balloon", "scenery")
def balloon(b: Build) -> None:
    st = b.style
    r = b.pick(4, 6, 8)
    cy = r + b.pick(6, 7, 8)
    colours = b.rng.sample([st.dye, st.dye2, "red", "yellow", "orange", "light_blue", "lime", "white", "purple"], 2)
    stripes = b.rng.choice((6, 8, 12))
    for x in range(-r, r + 1):
        for y in range(-r - 1, r + 1):
            for z in range(-r, r + 1):
                squeeze = 1 + (.0 if y > 0 else .55 * (-y / r) ** 2)
                far = math.sqrt((x * squeeze) ** 2 + (z * squeeze) ** 2 + y * y)
                if far <= r + .2:
                    if far > r - 1.05:
                        k = int((math.atan2(z + .01, x + .01) / math.pi + 1) * stripes / 2)
                        band = y == 0 or y == 1
                        b.set(x, cy + y, z, (colours[0] if (k % 2 == 0) != band else colours[1]) + "_wool")
                    else:
                        b.set(x, cy + y, z, "air")
    k = b.pick(1, 2, 2)
    b.fill(-k, 1, -k, k, 1, k, B.full(st.floor))
    b.ring(-k, -k, k, k, 2, 2, B.full(st.trim) if st.trim in B.WOODS else B.full(st.floor))
    b.fill(-k + 1, 2, -k + 1, k - 1, 4, k - 1, "air")
    b.set(0, 1, 0, "netherrack")
    b.set(0, 2, 0, "campfire[lit=true,signal_fire=true]")
    low = min(y for x, y, z in b.cells if abs(x) == k and abs(z) == k and y > 4 and not b.empty(x, y, z)) \
        if any(abs(x) == k and abs(z) == k and y > 4 and not b.empty(x, y, z) for x, y, z in b.cells) else cy
    for x in (-k, k):
        for z in (-k, k):
            for y in range(3, low):
                b.set(x, y, z, b.fence() if y < 4 else "chain[axis=y]")
    b.fill(0, cy - r - 1, 0, 0, cy - r + 1, 0, "air")
    if k > 1:
        b.chest(1, 2, -1, "south", "simple_dungeon")
        b.set(-1, 2, -1, "barrel[facing=up]")
    b.set(0, 2, k, State(st.floor + "_fence_gate", (("facing", "south"),)))
    for x in (-k - 1, k + 1):              # bags of sand
        b.set(x, 1, 0, "brown_wool")
    ground(b, -k - 4, -k - 4, k + 4, k + 4)
    b.set(0, 1, k + 1, b.stair(st.floor, "north"))
    for x, z in ((-k - 3, 0), (k + 3, 0)):
        if (x, 0, z) in b.cells:
            b.set(x, 1, z, b.fence())
    b.entry = None


@kind("camp", "scenery")
def camp(b: Build) -> None:
    st = b.style
    r = b.pick(6, 8, 11)
    ground(b, -r, -r, r, r, plants=.08)
    b.disc(0, 0, 1.2, 0, 0, st.path if B.is_full(st.path) else "coarse_dirt")
    b.set(0, 1, 0, "soul_campfire[lit=true]" if st.light == "soul_lantern" else "campfire[lit=true]")
    seats = [(0, -3, "x"), (3, 0, "z"), (-3, 0, "z")]
    for x, z, axis in seats:
        for i in (-1, 0, 1):
            px, pz = (x + i, z) if axis == "x" else (x, z + i)
            b.set(px, 1, pz, b.post(axis))
    tents = [(0, -r + 1, 0), (-r + 3, r - 5, 1), (r - 3, r - 5, 1)][:b.pick(1, 3, 3)]
    if b.size == "large":
        tents += [(-r + 3, -r + 4, 1), (r - 3, -r + 4, 1)]
    dyes = b.rng.sample([st.dye, st.dye2, "white", "green", "brown", "red"], 6)
    for i, (x, z, _) in enumerate(tents):
        z = max(z, -r + 2) if i == 0 else z
        wool = dyes[i % len(dyes)] + "_wool"
        for dz in range(0, 4):
            pz = z + dz - (1 if i == 0 else 0)
            for dx, y in ((-2, 1), (2, 1), (-1, 2), (1, 2), (0, 3)):
                b.set(x + dx, y, pz, wool)
            for dx in (-1, 0, 1):
                b.set(x + dx, 1, pz, "air")
            b.set(x, 2, pz, "air")
            if dz == 0:
                for dx, y in ((-1, 1), (0, 1), (1, 1), (0, 2)):
                    b.set(x + dx, y, pz, wool)
        pz = z - (1 if i == 0 else 0)
        b.bed(x - 1, 1, pz + 2, "north", dyes[(i + 1) % len(dyes)])
        b.chest(x + 1, 1, pz + 1, "south", "pillager_outpost" if i else "village/village_plains_house")
        b.set(x, 2, pz + 1, "lantern[hanging=true]")
    for x, z, block in ((4, 4, "barrel[facing=up]"), (-4, 4, "crafting_table"), (5, 4, "hay_block"),
                        (-4, -3, "cauldron"), (4, -3, b.post("x"))):
        if free(b, x, z, 0, 3):
            b.set(x, 1, z, block)
    for x, z in ((r - 2, 1), (-r + 2, 1)):
        if free(b, x, z, 0, 3):
            lamp_post(b, x, z, 3)
    b.entry = None
    for x, z in ((r - 2, r - 2), (-r + 2, -1), (r - 3, 0)):
        if b.size != "small" and free(b, x, z, 1, 7) and b.chance(.6):
            tree(b, x, z)


@kind("graveyard", "scenery")
def graveyard(b: Build) -> None:
    st = b.style
    w, d = b.pick((10, 10), (14, 14), (20, 18))
    b.fill(0, 0, 0, w, 0, d, [(st.ground, 5), ("coarse_dirt" if not st.hot else "soul_soil", 1)])
    for x in range(w + 1):
        for z in range(d + 1):
            if x in (0, w) or z in (0, d):
                b.set(x, 0, z, B.full(st.stone))
                post = (x % 5 == 0 and z in (0, d)) or (z % 5 == 0 and x in (0, w)) or (x in (0, w) and z in (0, d))
                b.set(x, 1, z, B.full(st.stone) if post else "iron_bars")
                b.set(x, 2, z, b.fence(st.stone) if post else "air")
    mid = w // 2
    for x in range(mid - 1, mid + 2):
        b.fill(x, 1, d, x, 3, d, "air" if x == mid else B.full(st.stone))
        b.set(x, 4, d, b.slab(st.stone) if x != mid else B.full(st.stone))
        b.set(x, 0, d, B.full(st.stone))
    b.set(mid, 5, d, b.slab(st.stone))
    b.set(mid, 3, d, "soul_lantern[hanging=true]")
    for z in range(1, d):
        b.set(mid, 0, z, st.path)
    # a small tomb at the back
    hx, hz = b.pick(2, 2, 3), b.pick(3, 4, 5)
    stone = b.aged(st.stone)
    b.fill(mid - hx, 0, 1, mid + hx, 4, hz, stone)
    b.fill(mid - hx + 1, 1, 2, mid + hx - 1, 3, hz - 1, "air")
    b.door(mid, 1, hz, wood="dark_oak" if not st.hot else st.floor)
    b.chest(mid - hx + 1, 1, 2, "south", "simple_dungeon")
    b.set(mid + hx - 1, 1, 2, "skeleton_skull[rotation=8]")
    gable(b, mid - hx, 1, mid + hx, hz, 5, st.stone, st.stone, stone, along="z", over=0)
    names = ["poppy", "wither_rose", "azure_bluet", "lily_of_the_valley"]
    for x in range(2, w - 1, 3):
        for z in range(hz + 2 if abs(x - mid) <= hx + 1 else 2, d - 2, 4):
            if abs(x - mid) < 2 or not b.empty(x, 1, z):
                continue
            kind_ = b.rng.randrange(4)
            head = b.rng.choice(("stone_bricks", "cobblestone", "polished_andesite", st.stone))
            if kind_ == 0:
                b.set(x, 1, z, B.full(head) if head in B.WITH_STAIRS else "stone_bricks")
                b.set(x, 2, z, b.slab(head))
            elif kind_ == 1:
                b.set(x, 1, z, "cobblestone_wall")
                b.set(x, 2, z, "cobblestone_wall")
            elif kind_ == 2:
                b.set(x, 1, z, b.stair(head, "north"))
            else:
                b.set(x, 1, z, "chiseled_stone_bricks")
                b.set(x, 2, z, "skeleton_skull[rotation=0]" if b.chance(.4) else "candle[lit=true,candles=2]")
            for dz in (1, 2):
                b.set(x, 0, z + dz, "podzol" if not st.hot else "soul_sand")
            if b.chance(.6) and not st.hot:
                b.set(x, 1, z + 1, b.rng.choice(names))
    b.set(1, 0, d - 2, "coarse_dirt")
    if not st.hot and st.key != "end":     # a bare tree
        for y in range(1, 5):
            b.set(w - 2, y, 2, b.post())
        for x, y, z in ((w - 3, 4, 2), (w - 1, 3, 2), (w - 2, 5, 2), (w - 3, 5, 2), (w - 2, 4, 3)):
            b.set(x, y, z, b.post("x"))
    b.entry = (mid, d + 1)
    surroundings(b, 1, lamps=0)


@kind("portal", "scenery")
def portal(b: Build) -> None:
    st = b.style
    w, high = b.pick((2, 3), (3, 4), (5, 7))
    broken = b.chance(.45)
    x0, x1 = -(w // 2) - 1, w - w // 2
    r = b.pick(4, 6, 8)
    b.disc(0, 0, r, 0, 0, [("netherrack", 4), ("magma_block", 1), (B.full(st.stone), 2)] if not st.hot else
           [("polished_blackstone_bricks", 3), ("blackstone", 2), ("gilded_blackstone", 1)])
    stone = b.aged(st.stone)
    b.fill(x0 - 2, 0, -2, x1 + 2, 0, 2, stone)
    b.fill(x0 - 1, 1, -1, x1 + 1, 1, 1, stone)
    for x in range(x0 - 1, x1 + 2):
        b.set(x, 1, 2, b.stair(st.stone, "north"))
        b.set(x, 1, -2, b.stair(st.stone, "south"))
    for x in range(x0, x1 + 1):
        for y in range(1, high + 3):
            if x in (x0, x1) or y in (1, high + 2):
                gone = broken and y > 2 and b.chance(.3)
                b.set(x, y, 0, "air" if gone else "crying_obsidian" if broken and b.chance(.25) else "obsidian")
            else:
                b.set(x, y, 0, "air" if broken else "nether_portal[axis=x]")
    for s, x in ((-1, x0 - 2), (1, x1 + 2)):
        tall = high + 1 if not broken else b.rng.randint(2, high + 1)
        for z in (-2, 2):
            b.fill(x, 1, z, x, tall, z, stone)
            b.set(x, tall + 1, z, "gold_block" if b.chance(.3) else b.slab(st.stone))
        if not broken:
            b.fill(x, tall, -1, x, tall, 1, b.slab(st.stone, "top"))
    b.chest(x1 + 1, 2, 1, "south", "ruined_portal")
    if broken:
        b.set(x0 - 1, 2, 1, "gold_block")
    b.entry = None
    surroundings(b, 1)


@kind("stone_circle", "scenery")
def stone_circle(b: Build) -> None:
    st = b.style
    r = b.pick(5, 8, 12)
    n = b.pick(6, 8, 12)
    ground(b, -r - 3, -r - 3, r + 3, r + 3)
    rock = [("stone", 4), ("andesite", 2), ("mossy_cobblestone", 1.4), ("cobblestone", 1)] if not st.hot else \
        [("blackstone", 4), ("basalt", 1), ("gilded_blackstone", .4)]
    if st.key in ("desert", "badlands", "end", "deep_dark", "beach"):
        rock = b.aged(st.stone)
    high = b.pick(3, 5, 6)
    tops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        tall = high if b.chance(.75) else b.rng.randint(1, high - 1)
        wide = b.pick(0, 1, 1)
        side = abs(math.sin(a)) > .7
        for k in range(0, wide + 1):
            b.fill(x + (k if side else 0), 0, z + (0 if side else k), x + (k if side else 0), tall,
                   z + (0 if side else k), rock)
        tops.append((x, z, tall))
    for (x, z, t), (x2, z2, t2) in zip(tops, tops[1:] + tops[:1]):          # stones laid across
        if t == t2 == high and b.chance(.6):
            steps_ = max(abs(x2 - x), abs(z2 - z))
            for k in range(steps_ + 1):
                b.set(round(x + (x2 - x) * k / steps_), high + 1, round(z + (z2 - z) * k / steps_), b.mix(rock))
    b.disc(0, 0, 2.2, 0, 0, rock)
    b.fill(-1, 1, 0, 1, 1, 0, b.mix(rock))
    b.set(0, 2, 0, "enchanting_table" if b.chance(.4) else "amethyst_cluster[facing=up]")
    for x, z in ((-2, 2), (2, 2), (-2, -2), (2, -2)):
        b.set(x, 1, z, "candle[candles=3,lit=true]")
        b.set(x, 0, z, b.mix(rock))
    b.entry = None


@kind("maze", "scenery")
def maze(b: Build) -> None:
    st = b.style
    n = b.pick(6, 9, 14)
    side = 2 * n
    hedge = {"spruce": "spruce_leaves", "chorus": "purpur_block", "mushroom": "oak_leaves"}.get(
        st.tree[1], "azalea_leaves" if st.tree[1] == "azalea" else B.leaves(st.tree[1]))
    if st.flat or st.key in ("mountains", "dripstone", "deep_dark", "basalt", "soul_valley", "nether_wastes"):
        hedge = b.aged(st.stone)
    floor = st.path if B.is_full(st.path) else "coarse_dirt"
    b.fill(0, 0, 0, side, 0, side, [(floor, 3), ("gravel", 1)])
    b.fill(0, 1, 0, side, 3, side, hedge)
    seen, stack = {(n // 2, n - 1)}, [(n // 2, n - 1)]

    def carve(x, z):
        b.fill(x, 1, z, x, 3, z, "air")
    carve(2 * (n // 2) + 1, side)
    carve(2 * (n // 2) + 1, side - 1)
    while stack:
        x, z = stack[-1]
        ways = [(dx, dz) for dx, _, dz in SIDES.values()
                if 0 <= x + dx < n and 0 <= z + dz < n and (x + dx, z + dz) not in seen]
        if not ways:
            stack.pop()
            continue
        dx, dz = b.rng.choice(ways)
        carve(2 * x + 1 + dx, 2 * z + 1 + dz)
        carve(2 * (x + dx) + 1, 2 * (z + dz) + 1)
        seen.add((x + dx, z + dz))
        stack.append((x + dx, z + dz))
    c = 2 * (n // 2) + 1                   # the goal in the middle
    m = 2 * ((n - 1) // 2) + 1
    b.fill(c - 1, 1, m - 1, c + 1, 3, m + 1, "air")
    b.fill(c - 1, 0, m - 1, c + 1, 0, m + 1, B.full(st.stone))
    b.chest(c, 1, m, "south", "simple_dungeon")
    for x, z in ((c - 1, m - 1), (c + 1, m - 1)):
        b.set(x, 1, z, b.fence())
        b.lamp(x, 2, z)
    for x in range(1, side, 2):
        for z in range(1, side, 2):
            if b.empty(x, 1, z) and b.chance(.07) and (x, z) != (c, side - 1):
                b.set(x, 0, z, "glowstone")
    b.set(c - 1, 4, side, "lantern[hanging=false]")
    b.set(c + 1, 4, side, "lantern[hanging=false]")
    for x in (c - 1, c + 1):
        b.fill(x, 1, side, x, 3, side, B.full(st.stone))
    b.entry = (c, side + 1)
    surroundings(b, 1, lamps=0)


@kind("great_tree", "scenery")
def great_tree(b: Build) -> None:
    """A tree far bigger than any that grows in the game."""
    st, rng = b.style, b.rng
    trunk = st.tree[0] if st.tree[0] in B.WOODS else st.post
    leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves" if st.tree[1] == "azalea" else \
        "red_mushroom_block" if st.tree[1] == "mushroom" else B.leaves(st.post)
    high = b.pick(10, 15, 20)
    r = b.pick(5, 7, 10)
    ground(b, -r, -r, r, r)
    lean = rng.uniform(-.12, .12), rng.uniform(-.12, .12)
    for y in range(0, high):
        thick = b.pick(1.2, 1.7, 2.3) * (1 - .6 * y / high) + (1.6 * max(0, 1 - y / 3) if y < 3 else 0)
        b.disc(round(lean[0] * y), round(lean[1] * y), thick, y, y, b.post("y", trunk))
    tips = [(round(lean[0] * high), high + 1, round(lean[1] * high))]
    n = b.pick(4, 6, 8)
    for i in range(n):                     # branches
        a = 2 * math.pi * i / n + rng.uniform(-.3, .3)
        y0 = high * rng.uniform(.5, .85)
        long = r * rng.uniform(.5, .72)
        for k in range(int(long * 2) + 1):
            t = k / 2
            x, y, z = round(lean[0] * y0 + math.cos(a) * t), round(y0 + t * .5), round(lean[1] * y0 + math.sin(a) * t)
            b.set(x, y, z, b.post("x" if abs(math.cos(a)) > .7 else "z", trunk))
        tips.append((x, y, z))
    for i, (x, y, z) in enumerate(tips):
        q = (b.pick(2.6, 3.2, 4.2) if i else b.pick(3, 4, 5.2)) + rng.uniform(-.4, .2)
        for dx in range(-5, 6):
            for dy in range(-3, 4):
                for dz in range(-5, 6):
                    d = math.sqrt(dx * dx + (dy * 1.55) ** 2 + dz * dz)
                    if d <= q and (d < q - .8 or rng.random() < .65) and max(abs(x + dx), abs(z + dz)) <= 15:
                        b.set(x + dx, y + dy, z + dz, leaf, keep=True)
    for p in [p for p, s in b.cells.items() if s.name == leaf and rng.random() < .05]:
        x, y, z = p
        if b.empty(x, y - 1, z) and y > 5 and st.tree[1] in ("crimson", "warped", "pale_oak"):
            b.set(x, y - 1, z, "shroomlight" if st.tree[1] != "pale_oak" else "pale_hanging_moss[tip=true]")
        elif b.empty(x, y - 1, z) and y > 5 and rng.random() < .35:
            b.set(x, y - 1, z, B.log(trunk) + "[axis=y]")
            b.lamp(x, y - 2, z, hanging=True)
    b.entry = None

