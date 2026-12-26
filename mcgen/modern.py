"""Buildings of today: homes, services, traffic and work."""

from __future__ import annotations

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import Room, cellar, furnish, ladder, surroundings
from .shapes import concrete, dress, shell, sign

HOME = "village/village_plains_house"
ROAD, LINE_, WALK = "gray_concrete", "white_concrete", "smooth_stone"


def today(b: Build, wall: str = "white_concrete", trim: str = "gray_concrete", glass: str = "light_gray") -> None:
    """Plain walls and big panes; wood and colours stay those of the biome."""
    dress(b, wall=wall, base="stone_bricks" if not b.style.hot else b.style.base, trim=trim, roof="smooth_quartz",
          stone="polished_andesite", accent="smooth_quartz", glass=glass + "_stained_glass_pane", flat=True, path=WALK,
          light="lantern")


def block(b: Build, x0, z0, x1, z1, floors: int, high: int = 3, look: str = "strip", wall=None, door: bool = True,
          y0: int = 0, trim: str = "") -> list[Room]:
    """A house of storeys with a flat roof.  ``look``: strip, grid or curtain."""
    st, rooms = b.style, []
    wall, trim = wall or st.wall, trim or st.trim
    mid = (x0 + x1) // 2
    for i in range(floors):
        y = y0 + i * (high + 1)
        rooms.append(shell(b, x0, y, z0, x1, y + high + 1, z1, wall, B.full(st.floor), "smooth_stone"))
        b.ring(x0, z0, x1, z1, y, y, trim)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                on_x, on_z = z in (z0, z1), x in (x0, x1)
                if on_x == on_z:
                    continue
                along = x - x0 if on_x else z - z0
                last = x1 - x0 if on_x else z1 - z0
                near = min(along, last - along)
                lit = {"strip": near >= 1 and near % 6 != 0, "grid": near % 3 != 0, "curtain": near % 5 != 0}[look]
                if lit:
                    b.fill(x, y + (1 if look == "curtain" else 2), z, x, y + (high if look != "grid" else high - 1 or 2), z, st.glass)
    top = y0 + floors * (high + 1)
    b.fill(x0, top, z0, x1, top, z1, "smooth_stone")
    b.ring(x0, z0, x1, z1, top, top, trim)
    b.ring(x0, z0, x1, z1, top + 1, top + 1, b.slab("smooth_quartz"))
    for low, up in zip(rooms, rooms[1:]):
        ladder(b, low, up)
    if door:
        b.fill(mid - 1, y0 + 1, z1, mid + 1, y0 + 3, z1, wall)
        entrance(b, mid, y0 + 1, z1)
        for i in (1, 2):
            rooms[0].keep(mid, z1 - i)
        b.entry = (mid, z1 + 1)
    b.top = top
    if b.cellar and y0 == 0:
        cellar(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, rooms[0])
    return rooms


def entrance(b: Build, x, y, z, double: bool = False) -> None:
    """An iron door that opens by a button, or two."""
    for i, hinge in ((0, "left"), (1, "right"))[:2 if double else 1]:
        b.door(x + i, y, z, hinge=hinge, wood="iron")
    side = x + (2 if double else 1)
    for dz, way in ((1, "south"), (-1, "north")):
        b.set(side, y + 1, z + dz, sign("stone_button", face="wall", facing=way))


def roof_things(b: Build, x0, z0, x1, z1, y) -> None:
    """Fans, tanks and masts."""
    spots = [(x, z) for x in range(x0 + 2, x1 - 1) for z in range(z0 + 2, z1 - 1) if b.empty(x, y, z)]
    b.rng.shuffle(spots)
    for (x, z), what in zip(spots, ("fan", "fan", "mast", "box")):
        if what == "fan" and b.empty(x, y, z):
            b.set(x, y, z, "iron_block")
            b.set(x, y + 1, z, "iron_trapdoor[facing=north,half=bottom,open=false]")
        elif what == "mast":
            b.fill(x, y, z, x, y + 2, z, "iron_bars")
            b.set(x, y + 3, z, "lightning_rod[facing=up]")
        elif b.empty(x, y, z):
            b.set(x, y, z, "polished_andesite")


def letters(b: Build, x, y, z, text: str, block_: str) -> None:
    """Big letters on a wall that looks south."""
    font = {"H": "101 101 111 101 101", "B": "110 101 110 101 110", "A": "010 101 111 101 101", "K": "101 110 100 110 101",
            "I": "1 1 1 1 1", "N": "101 111 111 101 101", "O": "111 101 101 101 111", "+": "010 111 010",
            "S": "111 100 111 001 111", "P": "111 101 111 100 100", "E": "111 100 110 100 111", "T": "111 010 010 010 010"}
    for c in text:
        rows = font[c].split()
        for i, row in enumerate(rows):
            for j, on in enumerate(row):
                if on == "1":
                    b.set(x + j, y + len(rows) - 1 - i, z, block_)
        x += len(rows[0]) + 1


def car(b: Build, x, y, z, dye: str, along: str = "z") -> None:
    """A car, its front to the south or the east."""
    def put(u, h, v, what):
        b.set(*((x + u, y + h, z + v) if along == "z" else (x + v, y + h, z + u)), what)
    body, front = concrete(dye), "south" if along == "z" else "east"
    for u in (0, 1):
        for v in range(4):
            put(u, 0, v, body if v in (1, 2) else "black_concrete")
        put(u, 1, 0, b.stair("smooth_quartz", front) if dye == "white" else body)
        put(u, 1, 1, "black_stained_glass")
        put(u, 1, 2, "black_stained_glass")
        put(u, 1, 3, "iron_trapdoor[half=bottom,facing=north,open=false]")
        for v in (1, 2):
            put(u, 2, v, dye + "_carpet")


def road(b: Build, x0, z0, x1, z1) -> None:
    b.fill(x0, 0, z0, x1, 0, z1, [(ROAD, 5), ("gray_concrete", 1), ("light_gray_concrete", .15)])
    mid = (z0 + z1) // 2
    for x in range(x0, x1 + 1):
        if x % 3:
            b.set(x, 0, mid, LINE_)


@kind("modern_house")
def modern_house(b: Build) -> None:
    today(b)
    st = b.style
    w, d = b.pick((8, 7), (11, 8), (14, 9))
    wood = B.full(st.floor)
    rooms = block(b, 0, 0, w, d, 1, 3, "strip")
    furnish(rooms[0], ["counter", "oven", "table", "tank", "chest:" + HOME, "plant", "rug", "lamp", "seat"])
    y = b.top
    if b.size != "small":                  # an upper floor that juts out over the terrace
        up = block(b, 3, -1, w + 2, d - 3, 1, 3, "curtain", wood, door=False, y0=y)
        for yy in range(1, y + 1):
            b.set(4, yy, 1, "ladder[facing=south]")
            b.set(4, yy, 0, "white_concrete")
        up[0].keep(4, 1), up[0].keep(4, 0), up[0].keep(4, 2)
        furnish(up[0], ["bed", "bed", "chest:" + HOME, "shelf", "plant", "rug", "lamp"])
        for x in range(0, w + 1):
            if x < 3:
                b.set(x, y + 1, 0, "glass_pane")
            b.set(x, y + 1, d, "glass_pane")
        for z in range(0, d + 1):
            b.set(0, y + 1, z, "glass_pane")
            if z > d - 3:
                b.set(w, y + 1, z, "glass_pane")
        b.door(w - 1, y + 1, d - 3)
        b.set(1, y + 1, d - 1, B.leaves(st.post))
        b.fill(w + 2, 1, d - 3, w + 2, y - 1, d - 3, "gray_concrete")
        b.fill(w + 2, 1, -1, w + 2, y - 1, -1, "gray_concrete")
    # a pool with a deck
    x0 = w + 4 if b.size != "small" else w + 2
    if not st.hot:
        b.fill(x0, 0, 1, x0 + 5, 0, d, wood)
        b.fill(x0 + 1, -2, 2, x0 + 4, -2, d - 1, "light_blue_concrete")
        b.fill(x0, -1, 1, x0 + 5, -1, d, "light_blue_concrete")
        b.fill(x0 + 1, -1, 2, x0 + 4, 0, d - 1, "water")
        b.set(x0, 1, 3, b.stair("smooth_quartz", "west"))
    b.fill(-1, 1, d + 1, -1, 1, d + 1, B.leaves(st.post))
    surroundings(b, 2, trees=1)


@kind("apartments")
def apartments(b: Build) -> None:
    today(b, wall=b.rng.choice(("light_gray_concrete", "white_concrete", "white_terracotta")))
    st = b.style
    w, d, floors = b.pick((10, 7, 3), (14, 8, 5), (20, 9, 5))
    rooms = block(b, 0, 0, w, d, floors, 3, "grid")
    accent = concrete(st.dye)
    for i, room in enumerate(rooms):
        furnish(room, ["lamp", "bed:" + b.rng.choice((st.dye, st.dye2, "lime", "yellow")), "oven", "chest:" + HOME, "plant", "bed",
                       "table", "shelf", "counter"][:6 + b.rng.randrange(4)])
        if i:
            for x in range(2, w - 1, 6):   # balconies
                y = i * 4
                b.fill(x, y, d + 1, x + 2, y, d + 2, "smooth_stone")
                for xx in (x, x + 1, x + 2):
                    b.set(xx, y + 1, d + 2, accent if i % 2 else st.glass)
                for xx in (x, x + 2):
                    b.set(xx, y + 1, d + 1, accent if i % 2 else st.glass)
                b.set(x + 1, y + 1, d, "air")
                b.set(x + 1, y + 2, d, "air")
                b.set(x + 1, y + 3, d, st.wall)
                room.keep(x + 1, d - 1)
    b.fill(0, 1, d, 0, b.top, d, accent)
    b.fill(w, 1, d, w, b.top, d, accent)
    roof_things(b, 0, 0, w, d, b.top + 1)
    surroundings(b, 3, trees=2)


@kind("skyscraper")
def skyscraper(b: Build) -> None:
    glass = b.rng.choice(("light_blue", "cyan", "blue", "gray"))
    today(b, wall="gray_concrete", glass=glass)
    r = b.pick(4, 5, 7)
    tall, y = b.pick(20, 26, 29), 0
    pane = glass + "_stained_glass"
    cut = [int(tall * .55), int(tall * .8), tall]
    for step, end in enumerate(cut):
        q = r - step
        while y < end:
            shell(b, -q, y, -q, q, min(y + 4, end), q, pane, "smooth_stone", "smooth_stone")
            b.ring(-q, -q, q, q, y, y, "smooth_quartz")
            for x in (-q, q):
                for z in (-q, q):
                    b.fill(x, y, z, x, min(y + 4, end), z, "light_gray_concrete")
            for s in range(-q + 2, q - 1, 2):
                for x, z in ((s, -q), (s, q), (-q, s), (q, s)):
                    b.fill(x, y + 1, z, x, min(y + 3, end), z, "gray_concrete" if s % 4 == q % 4 else pane)
            room = Room(b, -q + 1, -q + 1, q - 1, q - 1, y + 1, 3)
            for x in (-1, 0, 1):
                room.keep(x, 0)
            furnish(room, ["lamp", *b.rng.sample(["counter", "chest:village/village_cartographer", "shelf", "plant", "table", "bookshelf",
                                                 "lectern", "barrel:" + HOME], 4)])
            y = min(y + 4, end)
        b.ring(-q, -q, q, q, end, end, "smooth_quartz")
        b.fill(-q + 1, end, -q + 1, q - 1, end, q - 1, "smooth_stone")
    b.fill(-1, 1, 0, 1, tall - 1, 0, "light_gray_concrete")               # the shaft in the middle
    b.fill(0, 1, 1, 0, tall, 1, "air")
    for yy in range(1, tall + 1):
        b.set(0, yy, 1, "ladder[facing=south]")
    b.fill(-1, 1, r, 1, 3, r, "gray_concrete")
    entrance(b, 0, 1, r)
    b.set(0, tall + 1, 0, "iron_block")
    b.set(0, tall + 2, 0, "lightning_rod[facing=up]")
    q = r - 2
    for x in (-q, q):
        b.set(x, tall + 1, q, "redstone_block")
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=2)


@kind("shop")
def shop(b: Build) -> None:
    today(b)
    st = b.style
    w, d, h = b.pick((11, 9, 4), (16, 12, 5), (22, 15, 5))
    accent = concrete(st.dye)
    room = shell(b, 0, 0, 0, w, h + 1, d, st.wall, [("white_concrete", 1), ("light_gray_concrete", 1)], "smooth_stone")
    for x in range(1, w):
        if abs(x - w // 2) > 2:
            b.fill(x, 1, d, x, h - 1, d, st.glass)
    b.ring(0, 0, w, d, h + 1, h + 2, accent)
    b.fill(0, h + 1, d + 1, w, h + 1, d + 2, accent)
    b.fill(1, h + 1, d + 3, w - 1, h + 1, d + 3, b.slab("smooth_quartz"))
    m = w // 2
    entrance(b, m, 1, d, True)
    for x in range(3, w - 2, 3):           # rows of shelves
        for z in range(3, d - 4):
            b.set(x, 1, z, b.rng.choice(("barrel[facing=up]", "melon", "pumpkin", "hay_block", "bookshelf", "red_mushroom_block")))
            b.set(x, 2, z, b.rng.choice(("barrel[facing=west]", "bookshelf", "decorated_pot", "cake", "potted_poppy", "potted_cactus")))
            room.keep(x, z)
    for x in range(2, w - 1, 4):           # tills
        if abs(x - m) > 1:
            b.set(x, 1, d - 3, "smooth_quartz")
            b.set(x, 2, d - 3, sign("lever", face="floor", facing="north"))
    furnish(room, ["chest:" + HOME, "chest:village/village_butcher", "tank", "barrel:" + HOME, "furnace"])
    for x in range(3, w - 1, 5):
        for z in range(3, d - 1, 5):
            b.set(x, h + 1, z, "sea_lantern")
    letters(b, m - 5, h + 3, d, "SHOP", "white_concrete" if st.dye != "white" else "black_concrete")
    b.fill(m - 5, h + 3, d - 1, m + 9, h + 3, d - 1, "gray_concrete", keep=True)
    b.fill(0, 0, d + 1, w, 0, min(d + 7, 31), ROAD)
    for x in range(1, w, 4):
        b.fill(x, 0, d + 3, x, 0, min(d + 7, 31), LINE_)
    if b.size != "small":
        car(b, 2, 1, d + 4, b.rng.choice(("red", "blue", "yellow")))
        car(b, w - 4, 1, d + 4, b.rng.choice(("lime", "white", "orange")))
    b.entry = None
    surroundings(b, 1)


@kind("restaurant")
def restaurant(b: Build) -> None:
    """A diner with checked floor and a huge burger on the roof."""
    today(b, wall=b.rng.choice(("white_concrete", "light_blue_concrete", "pink_concrete")))
    st = b.style
    w, d = b.pick((9, 7), (12, 9), (16, 11))
    room = shell(b, 0, 0, 0, w, 5, d, st.wall, None, "smooth_stone")
    for x in range(1, w):
        for z in range(1, d):
            b.set(x, 0, z, "black_concrete" if (x + z) % 2 else "white_concrete")
    m = w // 2
    for x in range(1, w):
        if abs(x - m) > 1:
            b.fill(x, 2, d, x, 3, d, st.glass)
    for z in range(2, d - 1):
        for x in (0, w):
            b.set(x, 2, z, st.glass)
            b.set(x, 3, z, st.glass)
    b.ring(0, 0, w, d, 1, 1, "red_concrete")
    entrance(b, m, 1, d)
    b.fill(2, 1, 3, w - 2, 1, 3, "smooth_quartz")                       # the bar
    for x in range(2, w - 1, 2):
        b.set(x, 1, 4, b.stair("red_nether_bricks", "north"))
    for x in range(1, w):
        room.keep(x, 3), room.keep(x, 4), room.keep(x, 2)
    kitchen = Room(b, 1, 1, w - 1, 1, 1, 4)
    furnish(kitchen, ["smoker", "furnace", "tank", "smoker", "chest:village/village_butcher", "barrel:" + HOME])
    for x in range(2, w - 1, 4):
        if abs(x - m) > 1:
            b.set(x, 1, d - 2, b.fence("birch"))
            b.set(x, 2, d - 2, "white_carpet")
            for s, way in ((-1, "west"), (1, "east")):
                b.set(x + s, 1, d - 2, b.stair("red_nether_bricks", way))
    for x in range(2, w, 4):
        b.lamp(x, 4, d // 2, hanging=True)
    b.ring(0, 0, w, d, 6, 6, "red_concrete")
    q, cx, cz = b.pick(3, 3, 4), m, d // 2
    b.fill(cx - 1, 6, cz - 1, cx + 1, 6, cz + 1, "iron_block")
    layers = [("orange_terracotta", q), ("lime_concrete", q + .6), ("brown_terracotta", q), ("yellow_concrete", q + .4),
              ("red_concrete", q - .5), ("orange_terracotta", q), ("orange_terracotta", q - .4), ("orange_terracotta", q - 1.8)]
    for i, (what, r) in enumerate(layers):
        b.disc(cx, cz, r, 7 + i, 7 + i, what)
    b.entry = (m, d + 1)
    surroundings(b, 3, trees=1)


@kind("school")
def school(b: Build) -> None:
    today(b, wall="bricks" if not b.style.hot else b.style.wall)
    st = b.style
    w, d, floors = b.pick((12, 8, 1), (17, 9, 2), (24, 10, 2))
    rooms = block(b, 0, 0, w, d, floors, 4, "grid", trim="smooth_quartz")
    for room in rooms:
        b.fill(4, room.y + 1, 0, w - 4, room.y + 2, 0, "green_concrete")  # blackboards
        b.set(w // 2 + 1, room.y, 2, "lectern[facing=south]")
        for x in range(3, w - 2, 3):
            for z in range(4, d - 2, 2):
                b.set(x, room.y, z, b.stair(st.floor, "south", "top") if z % 4 else b.slab(st.floor, "top"))
                room.keep(x, z)
        furnish(room, ["shelf", "lamp", "shelf", "chest:village/village_cartographer", "plant", "cartography_table", "bookshelf"])
    m, top = w // 2, b.top
    b.fill(m - 2, top, d - 1, m + 2, top + 4, d + 0, st.wall)
    b.fill(m - 1, top + 1, d, m + 1, top + 3, d, "white_concrete")                # the clock
    b.set(m, top + 2, d, "black_concrete"), b.set(m, top + 3, d, "black_concrete"), b.set(m + 1, top + 2, d, "black_concrete")
    b.fill(m - 2, top + 5, d - 1, m + 2, top + 5, d, b.slab("smooth_quartz"))
    b.fill(w - 1, 1, d + 3, w - 1, b.pick(6, 8, 9), d + 3, "iron_bars")            # a flag
    flag = b.pick(6, 8, 9)
    for x in (1, 2, 3):
        b.set(w - 1 + x, flag, d + 3, concrete(st.dye)), b.set(w - 1 + x, flag - 1, d + 3, concrete(st.dye2))
    surroundings(b, 3, trees=2)


@kind("hospital")
def hospital(b: Build) -> None:
    today(b, glass="light_blue")
    w, d, floors = b.pick((11, 8, 2), (15, 10, 3), (22, 12, 4))
    rooms = block(b, 0, 0, w, d, floors, 3, "strip", trim="light_blue_concrete")
    for i, room in enumerate(rooms):
        furnish(room, ["lamp", "bed:white", "bed:white", "brewing_stand", "tank", "chest:village/village_temple", "bed:white", "plant",
                       "lectern", "shelf"][0 if i else 4:])
    m, top = w // 2, b.top
    b.fill(m - 3, top + 1, d, m + 3, top + 6, d, "white_concrete")
    letters(b, m - 1, top + 2, d + 0, "+", "red_concrete")
    b.fill(m, top + 1, d, m, top + 5, d, "red_concrete"), b.fill(m - 2, top + 3, d, m + 2, top + 3, d, "red_concrete")
    b.fill(m - 2, 4, d + 1, m + 2, 4, d + 3, "white_concrete")            # a roof over the way in
    for x in (m - 2, m + 2):
        b.fill(x, 1, d + 3, x, 3, d + 3, "iron_bars")
    if b.size != "small":                 # a landing place for helicopters
        r = b.pick(3, 3, 4)
        cx, cz = m, d // 2 - 1
        b.disc(cx, cz, r, top + 1, top + 1, "gray_concrete")
        b.disc(cx, cz, r, top + 1, top + 1, "yellow_concrete", inner=r - .8)
        for z in (-1, 0, 1):
            b.set(cx - 1, top + 1, cz + z, "white_concrete"), b.set(cx + 1, top + 1, cz + z, "white_concrete")
        b.set(cx, top + 1, cz, "white_concrete")
    b.entry = (m, d + 1)
    surroundings(b, 3, trees=2)


@kind("fire_station")
def fire_station(b: Build) -> None:
    today(b, wall="bricks" if not b.style.hot else b.style.wall)
    bays = b.pick(1, 2, 3)
    w, d = bays * 5 + 1, b.pick(9, 11, 12)
    room = shell(b, 0, 0, 0, w, 6, d, b.style.wall, "light_gray_concrete", "smooth_stone")
    b.ring(0, 0, w, d, 6, 6, "white_concrete")
    for i in range(bays):
        x = 1 + i * 5
        b.fill(x, 1, d, x + 3, 4, d, "air")
        for xx in range(x, x + 4):
            b.set(xx, 4, d, sign("iron_trapdoor", facing="south", half="top", open=True))
            for z in range(1, d):
                room.keep(xx, z)
        for z in range(3, d - 1):         # the engine
            b.fill(x + 1, 1, z, x + 2, 1, z, "black_concrete" if z in (4, d - 3) else "red_concrete")
            b.fill(x + 1, 2, z, x + 2, 2, z, "red_concrete")
            if z >= d - 3:
                b.fill(x + 1, 3, z, x + 2, 3, z, "light_blue_stained_glass" if z == d - 2 else "red_concrete")
            else:
                b.fill(x + 1, 3, z, x + 2, 3, z, "iron_trapdoor[facing=north,half=bottom,open=false]")
        b.set(x + 1, 4, d - 3, "ochre_froglight")
    # living rooms behind a second door and a tower for the hoses
    x0 = w
    side = block(b, x0, 0, x0 + 6, d, 1, 3, "strip")[0]
    furnish(side, ["bed:red", "bed:red", "chest:village/village_armorer", "crafting_table", "table", "lamp", "plant"])
    tall = b.pick(10, 13, 17)
    b.fill(x0 + 3, 1, 0, x0 + 6, tall, 3, "air")
    b.ring(x0 + 3, 0, x0 + 6, 3, 1, tall, b.style.wall)
    b.ring(x0 + 3, 0, x0 + 6, 3, tall - 2, tall - 2, b.style.glass)
    b.fill(x0 + 3, tall + 1, 0, x0 + 6, tall + 1, 3, "red_concrete")
    b.set(x0 + 4, tall + 2, 1, "bell[attachment=floor,facing=south]")
    b.fill(0, 0, d + 1, w, 0, d + 4, ROAD)
    b.entry = None
    surroundings(b, 2)


@kind("gas_station")
def gas_station(b: Build) -> None:
    today(b)
    st = b.style
    accent = concrete(st.dye)
    w, d = b.pick(10, 14, 20), 6
    rooms = block(b, 0, 0, w, d, 1, 3, "curtain")
    furnish(rooms[0], ["chest:" + HOME, "barrel:" + HOME, "counter", "shelf", "smoker", "lamp", "plant", "barrel:" + HOME])
    b.ring(0, 0, w, d, 5, 5, accent)
    z0, z1 = d + 3, d + b.pick(10, 11, 13)
    b.fill(0, 0, d + 1, w, 0, z1 + 2, ROAD)
    b.fill(0, 6, z0, w, 6, z1, "white_concrete")
    b.ring(0, z0, w, z1, 6, 7, accent)
    mz = (z0 + z1) // 2
    pumps = [w // 2] if b.size == "small" else [w // 4, w - w // 4]
    for x in pumps:
        b.fill(x, 1, mz - 2, x, 5, mz - 2, "light_gray_concrete"), b.fill(x, 1, mz + 2, x, 5, mz + 2, "light_gray_concrete")
        b.fill(x, 0, mz - 2, x, 0, mz + 2, "yellow_concrete")
        b.fill(x, 1, mz, x, 2, mz, accent)
        for s, way in ((-1, "west"), (1, "east")):
            b.set(x + s, 2, mz, sign("tripwire_hook", facing=way))
        b.set(x, 6, mz, "sea_lantern")
    car(b, pumps[-1] + 2, 1, mz - 2, b.rng.choice(("yellow", "blue", "orange")))
    b.fill(w + 2, 0, z1, w + 2, 6, z1, "light_gray_concrete")             # the price board
    b.fill(w + 2, 5, z1 - 2, w + 2, 9, z1, accent)
    for i, y in enumerate((8, 6)):
        b.fill(w + 2, y, z1 - 2, w + 2, y, z1, ("yellow_concrete", "white_concrete")[i])
    b.entry = None
    surroundings(b, 1)


@kind("factory")
def factory(b: Build) -> None:
    today(b, wall="bricks" if not b.style.hot else b.style.wall)
    st = b.style
    halls, d = b.pick(2, 3, 4), b.pick(9, 11, 14)
    w, h = halls * 6, b.pick(5, 6, 7)
    room = shell(b, 0, 0, 0, w, h, d, st.wall, "smooth_stone", "smooth_stone")
    b.fill(1, h, 1, w - 1, h, d - 1, "air")
    for i in range(halls):                 # a roof like the teeth of a saw
        x = i * 6
        for k in range(1, 6):
            top = h + (k + 1) // 2
            b.fill(x + k, top, 0, x + k, top, d, b.slab("cobbled_deepslate", "bottom" if k % 2 else "top"))
            for z in (0, d):
                b.fill(x + k, h, z, x + k, top - 1, z, st.wall)
        b.fill(x + 6, h, 0, x + 6, h + 3, d, st.wall)
        b.fill(x + 6, h, 1, x + 6, h + 2, d - 1, st.glass)
        b.fill(x + 6, h + 3, 0, x + 6, h + 3, d, "gray_concrete")
    b.fill(0, h, 0, 0, h, d, "gray_concrete")
    for x in range(2, w - 1):
        if x % 3:
            for z in (0, d):
                b.fill(x, 2, z, x, 3, z, st.glass)
    m = w // 2
    b.fill(m - 2, 1, d, m + 2, 4, d, st.wall)
    b.fill(m - 1, 1, d, m + 1, 3, d, "air")
    for z in range(1, d):
        room.keep(m, z)
    for z in range(3, d - 2):              # a belt with goods
        for x in (3, w - 3):
            b.set(x, 1, z, "smooth_stone_slab[type=top]"), b.set(x, 2, z, "gray_carpet")
            if z % 3 == 0:
                b.set(x, 2, z, b.rng.choice(("iron_block", "copper_block", "barrel[facing=up]", "raw_iron_block")))
            room.keep(x, z)
    furnish(room, ["blast_furnace", "blast_furnace", "chest:village/village_toolsmith", "tank", "blast_furnace", "anvil", "smithing_table",
                   "chest:village/village_toolsmith", "stonecutter", "grindstone"])
    for i in range(b.pick(1, 2, 3)):       # chimneys
        z, tall = 1 + i * 4, b.pick(13, 18, 23) - i * 2
        b.disc(-3, z, 1, 0, tall, b.aged("bricks"), inner=.5)
        b.disc(-3, z, 1, tall - 2, tall - 2, "white_concrete", inner=.5)
        b.set(-3, 0, z, "bricks"), b.set(-3, tall - 1, z, "hay_block"), b.set(-3, tall, z, "campfire[lit=true,signal_fire=true]")
        b.fill(-3, 1, z, -3, tall - 2, z, "bricks")
    b.entry = (m, d + 1)
    surroundings(b, 1)


@kind("train_station")
def train_station(b: Build) -> None:
    today(b, wall="bricks" if not b.style.hot else b.style.wall)
    st = b.style
    w = b.pick(15, 21, 27)
    house0, house1 = w // 2 - b.pick(4, 5, 7), w // 2 + b.pick(4, 5, 7)
    rooms = block(b, house0, 0, house1, 7, b.pick(1, 1, 2), 4, "grid", trim="smooth_quartz")
    for room in rooms:
        furnish(room, ["lamp", "cartography_table", "chest:village/village_cartographer", "seat", "seat", "counter", "plant", "barrel:" + HOME])
    m = (house0 + house1) // 2
    b.fill(m - 1, 6 if len(rooms) == 1 else 11, 7, m + 1, 8 if len(rooms) == 1 else 13, 7, "white_concrete")
    y = 7 if len(rooms) == 1 else 12
    b.set(m, y, 7, "black_concrete"), b.set(m, y + 1, 7, "black_concrete")
    b.fill(0, 0, 8, w, 1, 11, "smooth_stone")                             # the platform
    b.fill(0, 1, 11, w, 1, 11, "yellow_concrete")
    b.fill(m, 1, 8, m, 1, 8, b.stair("stone_bricks", "south"))
    for x in range(2, w, 6):
        b.fill(x, 2, 9, x, 4, 9, b.fence("dark_oak"))
        if x + 2 < w:
            b.set(x + 2, 2, 9, b.stair(st.floor, "north"))
    b.fill(0, 5, 8, w, 5, 11, b.slab("dark_oak"))
    for x in range(4, w, 6):
        b.lamp(x, 4, 10, hanging=True)
    for z in (13, 17) if b.size != "small" else (13,):
        b.fill(0, 0, z - 1, w, 0, z + 1, "gravel" if st.family != "soul_valley" else "soul_soil")
        for x in range(0, w + 1):
            if x % 2 == 0:
                b.fill(x, 0, z - 1, x, 0, z + 1, "spruce_planks")
            b.set(x, 1, z, sign("rail", shape="east_west"))
    # a train at the platform
    z = 13
    colour = concrete(st.dye)
    for c in range(b.pick(1, 2, 3)):
        x0 = 2 + c * 8
        b.fill(x0, 1, z - 1, x0 + 6, 1, z + 1, "gray_concrete")
        b.fill(x0, 2, z - 1, x0 + 6, 4, z + 1, colour)
        b.fill(x0 + 1, 2, z, x0 + 5, 4, z, "air")
        for x in (x0 + 1, x0 + 2, x0 + 4, x0 + 5):
            b.set(x, 3, z - 1, "light_blue_stained_glass"), b.set(x, 3, z + 1, "light_blue_stained_glass")
            b.set(x, 2, z, b.stair("birch", "west"))
        b.fill(x0 + 3, 2, z - 1, x0 + 3, 3, z - 1, "air")
        b.fill(x0, 5, z - 1, x0 + 6, 5, z + 1, "white_concrete")
        if c:
            b.set(x0 - 1, 2, z, "iron_block")
        else:
            b.fill(x0, 3, z - 1, x0, 3, z + 1, "light_blue_stained_glass")
            b.set(x0, 2, z, "sea_lantern")
    b.entry = None
    surroundings(b, 1)


@kind("cinema")
def cinema(b: Build) -> None:
    today(b, wall="black_concrete")
    st = b.style
    w, d, h = b.pick((10, 12, 6), (14, 16, 8), (18, 21, 10))
    shell(b, 0, 0, 0, w, h, d, b.rng.choice(("purple_concrete", "red_concrete", "blue_concrete")), "gray_concrete", "black_concrete")
    b.fill(2, 2, 1, w - 2, h - 2, 1, "white_concrete")                      # the screen shows a creeper
    cx, cy = w // 2, 2
    if h >= 8:
        b.fill(cx - 2, cy, 1, cx + 2, cy + 4, 1, "lime_concrete")
        for x, y in ((-1, 3), (1, 3), (0, 2), (-1, 1), (0, 1), (1, 1), (-1, 0), (1, 0)):
            b.set(cx + x, cy + y, 1, "black_concrete")
    for z in range(4, d - 4):              # seats
        lift = (z - 4) // 3
        b.fill(1, 0, z, w - 1, lift, z, "gray_concrete")
        if z % 2 == 0:
            for x in range(2, w - 1):
                if x != cx:
                    b.set(x, lift + 1, z, b.stair("red_nether_bricks" if not st.hot else "warped", "south"))
        for x in (1, w - 1):
            if z % 4 == 0:
                b.set(x, lift + 1, z, "red_candle[candles=2,lit=true]")
    b.fill(1, 1, d - 4, w - 1, h - 1, d - 4, "black_concrete")
    b.fill(cx, 1, d - 4, cx, (d - 9) // 3 + 3, d - 4, "air")
    for z in range(4, d - 4):              # the aisle goes down evenly
        lift = (z - 4) // 3
        b.set(cx, lift + 1, z, "red_carpet")
    for y in range(1, (d - 9) // 3 + 1):
        b.set(cx, y, d - 4, "ladder[facing=south]"), b.set(cx, y, d - 5, "gray_concrete")
    foyer = Room(b, 1, d - 3, w - 1, d - 1, 1, 4)
    foyer.keep(cx, d - 1), foyer.keep(cx, d - 2), foyer.keep(cx, d - 3)
    furnish(foyer, ["counter", "chest:" + HOME, "barrel:" + HOME, "plant", "jukebox"])
    entrance(b, cx, 1, d)
    for x in (cx - 3, cx + 3):
        b.fill(x - 1, 2, d, x + 1, 4, d, st.glass)
    b.fill(cx - 4, 5, d + 1, cx + 4, 5, d + 2, "white_concrete")            # lights over the door
    for x in range(cx - 4, cx + 5):
        b.set(x, 5, d + 3, "ochre_froglight" if x % 2 else "yellow_concrete")
    if b.size != "small":
        b.fill(cx - 5, h, d, cx + 5, h, d, "yellow_concrete")
        b.fill(cx - 1, 6, d + 1, cx + 1, h + 1, d + 1, "yellow_concrete")
        b.fill(cx, 7, d + 1, cx, h, d + 1, "red_concrete")
    b.entry = (cx, d + 1)
    surroundings(b, 2)


@kind("swimming_pool")
def swimming_pool(b: Build) -> None:
    today(b)
    st = b.style
    w, d = b.pick((13, 11), (18, 15), (25, 20))
    wet = "water"
    b.fill(0, -3, 0, w, 0, d, "white_concrete")
    x0, z0, x1, z1 = 3, 4, w - 3, d - 3
    b.fill(x0, -2, z0, x1, 0, z1, wet)
    b.fill(x0, -3, z0, x1, -3, z1, "light_blue_concrete")
    for z in range(z0 + 2, z1 - 1, 3):     # lanes
        b.fill(x0, -3, z, x1, -3, z, "blue_concrete")
    for x in range(0, w + 1):
        for z in range(0, d + 1):
            if not (x0 <= x <= x1 and z0 <= z <= z1) and (x + z) % 2 == 0:
                b.set(x, 0, z, "light_gray_concrete")
    tall = b.pick(5, 8, 10)                # a slide down into the water
    b.fill(x0 + 1, 1, 0, x0 + 2, tall, 1, "yellow_concrete")
    for y in range(1, tall + 1):
        b.set(x0, y, 1, "ladder[facing=west]")
    dye = concrete(st.dye if st.dye not in ("white", "yellow") else "orange")
    x, z, y = x0 + 2, 1, tall
    for k in range(tall * 2 - 1):
        x = min(x0 + 2 + k // 2, x1 - 1)
        z = 1 + min(max(0, k - tall), z0)
        yy = tall - k // 2
        if yy < 1:
            break
        for dz in (-1, 0, 1):
            b.set(x, yy, z + dz, dye, keep=True)
        b.set(x, yy + 1, z - 1, dye, keep=True)
    for x in range(x0 + 1, x1, 3):         # places to lie in the sun
        b.set(x, 1, d - 1, b.stair("smooth_quartz", "south")), b.set(x, 1, d - 2, b.slab("smooth_quartz"))
    for i, x in enumerate(range(x0 + 2, x1, 6)):
        b.fill(x, 1, d - 1, x, 3, d - 1, b.fence("birch"))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                b.set(x + dx, 3 if dx or dz else 4, d - 1 + dz, concrete(st.dye if (dx + dz) % 2 else "white"))
    b.fill(w - 1, 1, 1, w - 1, 3, 2, "smooth_quartz")                       # a diving board
    b.fill(x1 - 2, 1, 2, x1 - 2, 2, 2, "iron_bars"), b.fill(x1 - 2, 3, 2, x1 - 2, 3, 5, b.slab("smooth_quartz"))
    b.set(1, 1, 1, "bell[attachment=floor,facing=south]")
    b.ring(0, 0, w, d, 1, 1, "glass_pane", keep=True)
    b.fill(w // 2 - 1, 1, d, w // 2 + 1, 1, d, "air")
    b.entry = (w // 2, d + 1)
    surroundings(b, 2)


@kind("radio_tower")
def radio_tower(b: Build) -> None:
    today(b)
    tall, r = b.pick(16, 21, 25), b.pick(3, 4, 5)
    for y in range(0, tall):               # a lattice, red and white
        q = max(1, round(r * (1 - y / tall) ** .9 + .4))
        what = concrete("red" if y // 4 % 2 == 0 else "white")
        for x in (-q, q):
            for z in (-q, q):
                b.set(x, y, z, what)
        nxt = max(1, round(r * (1 - (y + 1) / tall) ** .9 + .4))
        if y % 4 == 0 or nxt != q:
            b.ring(-q, -q, q, q, y, y, what)
        elif q > 1:
            for u in range(round(-q + 2 * q * (y % 4 - 1) / 3), round(-q + 2 * q * (y % 4) / 3) + 1):
                for s in (-q, q):
                    b.set(u, y, s, "iron_bars", keep=True), b.set(s, y, u, "iron_bars", keep=True)
        if y:
            b.set(0, y, 0, "light_gray_concrete"), b.set(0, y, 1, "ladder[facing=south]")
    for y in (tall // 2, tall - 5):        # dishes
        cx = max(1, round(r * (1 - y / tall) ** .9 + .4)) + 1
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                b.set(cx + (1 if dy or dz else 0), y + dy, dz, "smooth_quartz")
        b.set(cx - 1, y, 0, "iron_block", keep=True)
    b.set(0, tall, 0, "redstone_block"), b.set(0, tall + 1, 0, "lightning_rod[facing=up]")
    room = block(b, r + 2, -3, r + 8, 3, 1, 3, "strip")[0]
    furnish(room, ["jukebox", "note_block", "lectern", "chest:" + HOME, "counter", "lamp"])
    surroundings(b, 2)


@kind("crane")
def crane(b: Build) -> None:
    """A building site: a tower crane over a house that is half done."""
    today(b)
    st = b.style
    tall, reach = b.pick(16, 21, 27), b.pick(11, 16, 21)
    for y in range(0, tall + 1):
        for x in (0, 2):
            for z in (0, 2):
                b.set(x, y, z, "yellow_concrete")
        if y % 3 == 0:
            b.ring(0, 0, 2, 2, y, y, "yellow_concrete")
        else:
            for x, z in ((1, 0), (1, 2), (0, 1), (2, 1)):
                b.set(x, y, z, "iron_bars")
        b.set(1, y, 1, "scaffolding[bottom=false,distance=0]") if y else None
    b.fill(-1, 0, -1, 3, 0, 3, "smooth_stone")
    b.fill(0, tall + 1, 0, 2, tall + 3, 2, "yellow_concrete")
    b.fill(1, tall + 2, 2, 2, tall + 2, 2, "light_blue_stained_glass")
    for x in range(-5, reach + 1):
        if not 0 <= x <= 2:
            b.set(x, tall + 1, 0, "yellow_concrete"), b.set(x, tall + 1, 2, "yellow_concrete")
            b.set(x, tall + 1, 1, "yellow_concrete" if x % 3 == 0 else "iron_bars")
            b.set(x, tall + 2, 1, "yellow_concrete" if x % 2 == 0 else "iron_bars")
    b.fill(-5, tall - 1, 0, -4, tall, 2, "polished_deepslate")
    b.set(1, tall + 4, 1, "yellow_concrete")
    hook = reach - 3
    drop = b.pick(5, 7, 9)
    b.fill(hook, tall - drop, 1, hook, tall, 1, "chain[axis=y]")
    b.fill(hook - 1, tall - drop - 1, 1, hook + 1, tall - drop - 1, 1, "iron_block")
    # what is being built
    x0, w, d = 6, b.pick(6, 9, 13), b.pick(7, 9, 11)
    floors = b.pick(1, 2, 3)
    for i in range(floors + 1):
        y = i * 4
        b.fill(x0, y, 0, x0 + w, y, d, "smooth_stone" if i < floors else [("smooth_stone", 2), ("air", 1)])
        if i < floors:
            for x in range(x0, x0 + w + 1, 3):
                for z in (0, d // 2, d):
                    b.fill(x, y + 1, z, x, y + 3, z, "light_gray_concrete")
    for x in range(x0, x0 + w + 1, 3):
        for z in (0, d):
            b.fill(x, floors * 4 + 1, z, x, floors * 4 + 1 + b.rng.randint(0, 1), z, "iron_bars")
    b.fill(x0, 1, 0, x0 + w // 2, 3, 0, "bricks", keep=True)
    b.fill(x0 + 1, 1, 2, x0 + 2, 1, 3, "bricks"), b.set(x0 + 1, 2, 2, "bricks")
    b.chest(x0 + w - 1, 1, 1, "south", "village/village_mason")
    for y in range(0, floors * 4 + 1):
        b.fill(x0 + 1, y, d + 1, x0 + 3, y, d + 1, "scaffolding[bottom=false,distance=0]")
    for x in range(-1, x0 + w + 2, 2):     # a fence
        b.set(x, 1, d + 3, "red_concrete" if x % 4 == 3 else "white_concrete")
        b.set(x, 0, d + 3, st.under)
    b.entry = None
    surroundings(b, 1)

