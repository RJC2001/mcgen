"""The city that never sleeps: neon, noodles and flying cars."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .future import LAB
from .kinds import kind
from .modern import entrance, roof_things
from .parts import Room, furnish, surroundings
from .places import END, LAND
from .shapes import dress, line, shell, sign

CITY = (*LAND, "deep_dark", *END)
NEON = {"magenta": "pearlescent_froglight[axis=y]", "lime": "verdant_froglight[axis=y]", "cyan": "sea_lantern", "orange": "ochre_froglight[axis=y]"}


def night(b: Build) -> tuple[str, str]:
    """Black walls and two colours of light."""
    one, two = b.rng.sample(sorted(NEON), 2)
    dress(b, wall="black_concrete", base="polished_blackstone", trim="polished_blackstone", roof="polished_blackstone", stone="polished_blackstone", accent="polished_blackstone",
          glass=one + "_stained_glass_pane", dye=one, dye2=two, light="end_rod", flat=True, path="gray_concrete", floor=b.style.floor)
    return one, two


def street(b: Build, x0, z0, x1, z1) -> None:
    b.fill(x0, 0, z0, x1, 0, z1, [("gray_concrete", 6), ("black_concrete", 1), ("light_gray_concrete", .3)])


def board(b: Build, x, y, z, wide: int, high: int, dye: str, other: str) -> None:
    """A lit sign on a wall that looks south, in letters nobody can read."""
    b.fill(x, y, z, x + wide - 1, y + high - 1, z, "black_concrete")
    for i in range(wide):
        for j in range(high):
            if i in (0, wide - 1) or j in (0, high - 1):
                b.set(x + i, y + j, z, NEON[dye])
            elif b.chance(.6):
                b.set(x + i, y + j, z, other + "_glazed_terracotta[facing=north]" if b.chance(.4) else NEON[other])


@kind("megablock", CITY)
def megablock(b: Build) -> None:
    """Homes stacked like boxes, wires and signs in between."""
    one, two = night(b)
    w, d, floors = b.pick((9, 7, 3), (14, 9, 5), (20, 11, 6))
    m = w // 2
    rooms = []
    for f in range(floors):
        y = f * 4
        b.fill(0, y, 0, w, y, d, "polished_blackstone"), b.fill(0, y + 1, 0, w, y + 3, d, "air")
        b.ring(0, 0, w, d, y + 1, y + 3, "gray_concrete" if f % 2 else "black_concrete")
        rooms.append(Room(b, 1, 1, w - 1, d - 1, y + 1, 3))
        for x in range(0, w - 2, 4):       # each unit sticks out its own way
            out = b.rng.choice((0, 0, 1, 2)) if f else 0
            col = b.rng.choice(("light_gray_concrete", "cyan_terracotta", "gray_concrete", "brown_terracotta"))
            if out and x + 3 <= w:
                b.fill(x, y, d, x + 3, y, d + out, "polished_blackstone"), b.fill(x, y + 1, d, x + 3, y + 3, d + out, col), b.fill(x + 1, y + 1, d - 0, x + 2, y + 2, d + out - 1, "air")
                b.fill(x, y + 4, d + 1, x + 3, y + 4, d + out, b.slab("polished_blackstone"))
                b.fill(x + 1, y + 2, d + out, x + 2, y + 2, d + out, b.rng.choice((one, two)) + "_stained_glass"), b.set(x, y, d + out, NEON[b.rng.choice((one, two))])
            elif f:
                b.fill(x + 1, y + 2, d, x + 2, y + 2, d, b.rng.choice((one, two, "yellow")) + "_stained_glass")
        for z in range(2, d - 1, 3):
            for x in (0, w):
                b.set(x, y + 2, z, b.rng.choice((one, two, "yellow", "black")) + "_stained_glass")
                if b.chance(.35):          # a fan box
                    b.set(x + (1 if x else -1), y + 1, z, "iron_block")
        b.fill(0, y, 0, w, y, 0, "gray_concrete")
    top = floors * 4
    b.fill(0, top, 0, w, top, d, "polished_blackstone"), b.ring(0, 0, w, d, top + 1, top + 1, "iron_bars")
    for low, up in zip(rooms, rooms[1:]):
        for y in range(low.y, up.y):
            b.set(1, y, 1, "ladder[facing=south]")
        low.keep(1, 1, 1), up.keep(1, 1, 1)
    b.fill(m - 1, 1, d, m + 1, 3, d, "black_concrete"), entrance(b, m, 1, d), rooms[0].keep(m, d - 1, 1)
    for room in rooms:
        furnish(room, b.rng.sample(["bed:" + one, "bed:" + two, "chest:" + LAB, "furnace", "plant", "jukebox", "bookshelf", "brewing_stand", "crafting_table", "tank", "table"], b.pick(5, 7, 9)))
        b.set((room.x0 + room.x1) // 2, room.y + 3, (room.z0 + room.z1) // 2, NEON[one])
    board(b, w - 3, 5, d + 1, 3, min(top - 5, 7), one, two) if b.empty(w - 1, 6, d + 1) else None
    b.fill(w + 1, 2, d - 1, w + 1, top - 1, d - 1, NEON[two]), b.fill(-1, 3, d - 1, -1, top + 1, d - 1, NEON[one])
    b.fill(2, top + 1, 2, 2, min(30, top + 5), 2, "iron_bars"), b.set(2, min(30, top + 5), 2, "redstone_block"), roof_things(b, 3, 1, w, d, top + 1)
    b.entry = (m, d + 1)
    surroundings(b, 2)
    for x, y, z in [p for p, s in b.cells.items() if p[1] == 0 and s.name == b.style.ground and p[2] > d]:
        b.set(x, 0, z, "gray_concrete")
        if b.get(x, 1, z).name in B.PLANTS:
            b.set(x, 1, z, "air"), b.set(x, 2, z, "air") if b.get(x, 2, z).name in B.PLANTS else None


@kind("noodle_bar", CITY)
def noodle_bar(b: Build) -> None:
    """A bar in the street under paper lanterns."""
    one, two = night(b)
    st = b.style
    w, d = b.pick((7, 6), (10, 7), (14, 9))
    wood = B.full(st.floor)
    street(b, -1, -1, w + 1, d + 5)
    b.fill(0, 1, 0, w, 5, d, "air"), b.ring(0, 0, w, d, 1, 5, "black_concrete"), b.fill(1, 1, d, w - 1, 4, d, "air")
    for x in range(1, w):                  # the bar with stools and a curtain
        if x != w - 1:
            b.set(x, 1, d, wood), b.set(x, 2, d, b.slab(st.floor)) if x % 3 else b.set(x, 2, d, "candle[candles=2,lit=true]" if x % 2 else "flower_pot")
            b.set(x, 1, d + 1, b.stair(st.floor, "south")) if x % 2 else None
        b.set(x, 4, d, (one if x % 2 else "white") + "_wool")
    b.fill(0, 6, 0, w, 6, d + 2, "polished_blackstone"), b.fill(0, 6, d + 3, w, 6, d + 3, b.stair("polished_blackstone", "north"))
    for x in range(1, w, 3):
        b.set(x, 5, d + 2, "chain[axis=y]"), b.set(x, 4, d + 2, NEON["orange"])
    room = Room(b, 1, 1, w - 1, d - 1, 1, 5)
    for x in range(1, w):
        room.keep(x, d - 1)
    for i, what in enumerate(("smoker[facing=south,lit=true]", "water_cauldron[level=3]", "furnace[facing=south,lit=true]", "barrel[facing=south]", "smoker[facing=south,lit=true]")):
        if i + 2 < w:
            b.set(i + 2, 1, 1, what), b.set(i + 2, 3, 1, b.slab(st.floor)), room.keep(i + 2, 1)
    furnish(room, ["chest:" + LAB, "barrel:village/village_butcher", "crafting_table", "plant:bamboo"])
    b.set(w // 2, 5, d // 2, NEON[two])
    m = w // 2                             # a steaming bowl on the roof
    y = 7
    r = b.pick(2, 3, 4)
    for i in range(r):
        q = r - (r - 1 - i) * .8
        b.disc(m, d // 2, q, y + i, y + i, "red_concrete" if i < r - 1 else "white_concrete", inner=q - 1.2 if i else -1)
    b.disc(m, d // 2, r - .9, y + r - 1, y + r - 1, [("yellow_concrete", 3), ("orange_concrete", 1)]), b.disc(m, d // 2, r - 1.2, y + 1, y + r - 2, "yellow_concrete") if r > 2 else None
    b.set(m - 1, y + r, d // 2, "white_concrete"), b.set(m, y + r, d // 2 - 1, "lime_concrete")
    line(b, (m + 1, y + r, d // 2), (m + 1 + r, y + 2 * r + 1, d // 2 - r), wood), line(b, (m + 1, y + r, d // 2 + 1), (m + 2 + r, y + 2 * r + 1, d // 2 - r + 1), wood)
    board(b, w + 1, 2, d, 3, b.pick(6, 7, 9), two, one)
    b.entry = (m, d + 6)
    surroundings(b, 1, lamps=0)


@kind("arcade", CITY)
def arcade(b: Build) -> None:
    one, two = night(b)
    w, d, h = b.pick((10, 9, 5), (14, 12, 6), (20, 16, 7))
    room = shell(b, 0, 0, 0, w, h, d, "black_concrete", None, "gray_concrete")
    m = w // 2
    for x in range(1, w):                  # a floor of squares
        for z in range(1, d):
            b.set(x, 0, z, "black_concrete" if (x + z) % 2 else ("purple_concrete" if (x // 2 + z // 2) % 2 else "blue_concrete"))
            if x % 4 == 2 and z % 4 == 2:
                b.set(x, h, z, NEON[one if (x + z) % 8 else two])
    screens = ("lime", "red", "yellow", "light_blue", "magenta", "orange")
    for i, x in enumerate(range(2, w - 1, 2)):                # machines along the back and in rows
        rows = [1] + list(range(5, d - 4, 4))
        for z in rows:
            if abs(x - m) < 2 and z > 1:
                continue
            b.set(x, 1, z, b.rng.choice(("blue", "purple", "red", "black")) + "_concrete"), b.set(x, 2, z, b.rng.choice(screens) + "_glazed_terracotta[facing=north]")
            b.set(x, 3, z, b.rng.choice(screens) + "_carpet"), b.set(x, 1, z + 1, b.stair("polished_blackstone", "south", "top"))
            room.keep(x, z), room.keep(x, z + 1), room.keep(x, z + 2), room.keep(x + 1, z)
    b.fill(m - 1, 1, d, m + 2, 3, d, "black_concrete"), entrance(b, m, 1, d, True)
    room.keep(m, d - 1, 1), room.keep(m + 1, d - 1, 1)
    furnish(room, ["jukebox", "chest:" + LAB, "note_block", "counter:cake", "barrel:" + LAB, "jukebox"])
    for x in range(1, w):                  # the front glows
        if not m - 1 <= x <= m + 2:
            b.fill(x, 1, d, x, 3, d, (one if x % 2 else two) + "_stained_glass")
    b.fill(0, 4, d + 1, w, 4, d + 1, NEON[one]), b.fill(0, h + 1, d, w, h + 1, d, NEON[two])
    beast = ("..#.....#..", "...#...#...", "..#######..", ".##.###.##.", "###########", "#.#######.#", "#.#.....#.#", "...##.##...")
    x0 = m - 5                             # an invader over the door
    b.fill(max(0, x0 - 1), h + 1, d, min(w, x0 + 11), h + 10, d, "black_concrete")
    for i, row in enumerate(beast):
        for j, c in enumerate(row):
            if c == "#":
                b.set(x0 + j, h + 9 - i, d, NEON["lime"])
    for x in (max(0, x0 - 1), min(w, x0 + 11)):
        b.fill(x, h + 1, d - 1, x, h + 5, d - 1, "iron_bars")
    b.entry = (m, d + 2)
    surroundings(b, 2)


@kind("hacker_den", CITY)
def hacker_den(b: Build) -> None:
    """Containers full of machines that hum."""
    one, two = night(b)
    n = b.pick(1, 2, 4)
    long = b.pick(9, 11, 12)
    dyes = b.rng.sample(("red", "blue", "orange", "green", "cyan", "brown"), 4)
    for i in range(n):
        x, y = (i % 2) * 6, (i // 2) * 5
        z = (i // 2) * 2
        b.fill(x, y, z, x + 5, y + 5, z + long, dyes[i] + "_terracotta"), b.fill(x + 1, y + 1, z + 1, x + 4, y + 4, z + long - 1, "air"), b.fill(x + 1, y, z + 1, x + 4, y, z + long - 1, "smooth_stone")
        for zz in range(z, z + long + 1, 2):                   # ribbed walls
            for xx in (x, x + 5):
                b.fill(xx, y + 1, zz, xx, y + 4, zz, dyes[i] + "_concrete")
        room = Room(b, x + 1, z + 1, x + 4, z + long - 1, y + 1, 4)
        for zz in range(z + 2, z + long - 3, 2):               # servers with lights
            b.set(x + 1, y + 1, zz, "black_concrete"), b.set(x + 1, y + 2, zz, "observer[facing=west]"), b.set(x + 1, y + 3, zz, "waxed_copper_bulb[lit=true]")
            b.set(x + 1, y + 1, zz + 1, "polished_blackstone"), b.set(x + 1, y + 2, zz + 1, "observer[facing=west]"), b.set(x + 1, y + 3, zz + 1, "black_concrete")
        for zz in range(z + 1, z + long):
            room.keep(x + 2, zz)
        b.set(x + 4, y + 1, z + 3, "polished_blackstone"), b.set(x + 4, y + 2, z + 3, one + "_stained_glass_pane"), b.set(x + 4, y + 1, z + 4, "polished_blackstone"), b.set(x + 4, y + 2, z + 4, two + "_stained_glass_pane")
        b.set(x + 3, y + 1, z + 3, "polished_blackstone_stairs[facing=west]"), room.keep(x + 3, z + 3, 1), room.keep(x + 4, z + 4)
        furnish(room, ["bed:black" if i == 0 else "brewing_stand", "chest:" + LAB, "tank" if i % 2 else "smoker", "plant:cactus" if i == 0 else "crafting_table"])
        b.set(x + 2, y + 5, z + long // 2, NEON[two if i % 2 else one])
        if y == 0:
            b.fill(x + 2, y + 1, z + long, x + 4, y + 3, z + long, dyes[i] + "_concrete"), b.door(x + 2, 1, z + long, wood="iron")
            b.set(x + 3, 2, z + long + 1, "stone_button[face=wall,facing=south]"), b.set(x + 3, 2, z + long - 1, "stone_button[face=wall,facing=north]")
            b.fill(x + 1, 0, z + long + 1, x + 3, 0, z + long + 2, "gray_concrete")
        else:                              # up from the roof of the one below
            b.set(x + 2, y + 1, z, "air"), b.set(x + 2, y + 2, z, "air")
            for yy in range(1, y + 1):
                b.set(x + 2, yy, -1, "ladder[facing=north]")
            b.set(x + 2, y, z - 1, "smooth_stone"), b.set(x + 2, y, z, "smooth_stone")
    top = (n - 1) // 2 * 5 + 5
    z0 = (n - 1) // 2 * 2
    for t in range(-3, 4):                 # a dish
        for s in range(-3, 4):
            if t * t + s * s < 11:
                b.set(2 + t, top + 5 + s, z0 + 4 + round((t * t + s * s) * .22), "light_gray_concrete")
    b.fill(2, top + 1, z0 + 4, 2, top + 4, z0 + 4, "iron_block"), b.set(2, top + 5, z0 + 5, "iron_block"), b.set(2, top + 5, z0 + 6, NEON[one])
    b.fill(4, top + 1, z0 + 1, 4, top + 6, z0 + 1, "iron_bars"), b.set(4, top + 7, z0 + 1, "redstone_block")
    b.entry = (2, long + 3)
    surroundings(b, 2, lamps=0)


FACES_ = (("..######..", ".########.", "##########", "##..##..##", "##..##..##", "##########", "##########", "###.##.###", ".##....##.", "..######.."),
          (".....##...", "....###...", "..#######.", ".####.####", "##########", "##########", ".#########", "..#######.", "....###...", ".....##..."),
          ("..##..##..", ".########.", "##########", "##########", "##########", ".########.", "..######..", "...####...", "....##....", ".........."))


@kind("hologram", CITY)
def hologram(b: Build) -> None:
    """A picture of light over a square."""
    one, two = night(b)
    k = b.pick(1, 2, 2)
    r = b.pick(5, 8, 10)
    b.disc(0, 0, r, 0, 0, "polished_blackstone"), b.disc(0, 0, r - 1, 0, 0, "gray_concrete"), b.disc(0, 0, r - 2, 0, 0, NEON[one], inner=r - 2.9)
    b.disc(0, 0, 2 * k, 1, 1, "polished_blackstone"), b.disc(0, 0, 2 * k - 1, 1, 1, NEON[two])
    picture = b.rng.choice(FACES_)
    y0 = 3 + k
    for y in range(2, y0 + 1):             # the beam
        b.disc(0, 0, .5 + (y - 2) * .5, y, y, one + "_stained_glass", inner=max(-1, (y - 2) * .5 - .6))
    for i, row in enumerate(picture):
        for j, c in enumerate(row):
            if c == "#":
                edge = any(not (0 <= i + a < 10 and 0 <= j + e < 10) or picture[i + a][j + e] != "#" for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                x, y = (j - 5) * k, y0 + (9 - i) * k + 1
                b.fill(x, y, 0, x + k - 1, y + k - 1, 0, (two if edge else one) + "_stained_glass")
                if edge and (i + j) % 3 == 0:
                    b.set(x, y, 0, NEON[two])
    b.fill(0, y0, 0, 0, y0 + 3 * k, 0, one + "_stained_glass", keep=True)
    for s in range(4):                     # projectors around
        a = math.pi / 4 + s * math.pi / 2
        x, z = round(math.cos(a) * (r - 1)), round(math.sin(a) * (r - 1))
        b.fill(x, 1, z, x, 2, z, "black_concrete"), b.set(x, 3, z, "end_rod[facing=up]")
    for s in (-1, 1):
        b.set(s * (r - 3), 1, r // 2, b.stair("polished_blackstone", "east" if s > 0 else "west"))
    b.chest(0, 1, -r + 2, "south", LAB)
    b.entry = (0, r + 1)
    surroundings(b, 2, lamps=0)


@kind("sky_car", CITY)
def sky_car(b: Build) -> None:
    """A car that has forgotten what wheels are for, at its landing."""
    one, two = night(b)
    h, r = b.pick(4, 8, 13), b.pick(5, 6, 8)
    b.disc(0, 0, 3, 0, 0, "gray_concrete"), b.disc(0, 0, 2, 0, h, "black_concrete"), b.disc(0, 0, 1, 1, h - 1, "air")
    for y in range(1, h + 1):
        b.set(0, y, -1, "ladder[facing=south]")
    for y in range(2, h, 3):
        b.disc(0, 0, 2, y, y, NEON[one], inner=1.4)
    b.disc(0, 0, r, h, h, "polished_blackstone"), b.disc(0, 0, r - 1, h, h, "gray_concrete"), b.disc(0, 0, r - 2, h, h, NEON[two], inner=r - 2.9)
    b.set(0, h, -1, "ladder[facing=south]")
    b.fill(0, 1, 2, 0, 2, 2, "air"), b.set(0, 1, 2, "air")
    for a in range(0, 360, 20):
        x, z = round(math.cos(math.radians(a)) * r), round(math.sin(math.radians(a)) * r)
        b.set(x, h + 1, z, "iron_bars")
    paint = b.rng.choice(("red", "blue", "yellow", "purple", "white")) + "_concrete"
    k = b.pick(3, 4, 6)
    y = h + 3
    zc = 1
    for z in range(-k, k + 1):             # a wedge with a glass top, on four lights
        t = (z + k) / (2 * k)
        w = 1 if b.size == "small" or t > .85 else 2
        b.fill(-w, y, zc + z, w, y, zc + z, "black_concrete"), b.fill(-w, y + 1, zc + z, w, y + 1, zc + z, paint)
        if .15 < t < .75:
            b.fill(-w + (w > 1), y + 2, zc + z, w - (w > 1), y + 2, zc + z, "black_stained_glass")
    for s in (-1, 1):
        w = 1 if b.size == "small" else 2
        b.set(s * w, y + 1, zc + k, NEON["cyan"]) if b.size == "small" else b.set(s, y + 1, zc + k, NEON["cyan"])
        b.set(s * w, y + 1, zc - k, "redstone_block"), b.set(s * w, y + 2, zc - k, paint), b.set(s * (w + 1), y + 2, zc - k, paint)
        for z in (-k + 1, k - 2):
            b.set(s * w, y - 1, zc + z, NEON[one]), b.set(s * w, h + 1, zc + z, one + "_stained_glass")
    b.chest(2 if r < 6 else 3, h + 1, -r + 2, "south", LAB), b.set(-2, h + 1, -r + 2, "polished_blackstone"), b.set(-2, h + 2, -r + 2, sign("lever", face="floor", facing="north"))
    b.entry = (0, 4)
    surroundings(b, 2, lamps=0)
