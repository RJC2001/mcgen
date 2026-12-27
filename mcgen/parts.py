"""Parts that buildings share: roofs, walls with windows, rooms, trees, ground."""

from __future__ import annotations

import math

from . import blocks as B
from .blocks import CLOCKWISE, COUNTER, OPPOSITE, SIDES, State
from .build import LIMIT, Build


# ---------------------------------------------------------------------------
# rooms and what stands in them
# ---------------------------------------------------------------------------
class Room:
    """The inside of a storey: ``y`` is the first free level, ``h`` how high it is."""

    def __init__(self, b: Build, x0, z0, x1, z1, y, h=3):
        self.b, self.x0, self.z0, self.x1, self.z1, self.y, self.h = b, x0, z0, x1, z1, y, h
        self.taken: set[tuple] = set()

    def keep(self, x: int, z: int, reach: int = 0) -> None:
        for dx in range(-reach, reach + 1):
            for dz in range(-reach, reach + 1):
                self.taken.add((x + dx, z + dz))

    def slots(self, tall: bool = False, wide: int = 1, corner: bool = False) -> list[tuple]:
        """Free places by the walls, ``(x, z, facing into the room)``."""
        b, found = self.b, []
        for x in range(self.x0, self.x1 + 1):
            for z in range(self.z0, self.z1 + 1):
                ways = [w for w, on in (("south", z == self.z0), ("north", z == self.z1),
                                        ("east", x == self.x0), ("west", x == self.x1)) if on]
                if not ways or (corner and len(ways) < 2):
                    continue
                for way in ways:
                    side = SIDES[CLOCKWISE[way]]
                    cells = [(x + side[0] * i, z + side[2] * i) for i in range(wide)]
                    if any(c in self.taken or not (self.x0 <= c[0] <= self.x1 and self.z0 <= c[1] <= self.z1)
                           or not b.empty(c[0], self.y, c[1]) for c in cells):
                        continue
                    back = SIDES[OPPOSITE[way]]
                    if tall and not all(B.is_full(b.get(c[0] + back[0], self.y + 1, c[1] + back[2]).name)
                                        for c in cells):
                        continue
                    found.append((x, z, way))
                    break
        return found

    def place(self, tall: bool = False, wide: int = 1, corner: bool = False):
        found = self.slots(tall, wide, corner) or (self.slots(tall, wide) if corner else [])
        if not found:
            return None
        x, z, way = self.b.rng.choice(found)
        side = SIDES[CLOCKWISE[way]]
        for i in range(wide):
            self.taken.add((x + side[0] * i, z + side[2] * i))
        return x, z, way

    def middle(self) -> tuple | None:
        """A free spot away from the walls."""
        spots = [(x, z) for x in range(self.x0 + 1, self.x1) for z in range(self.z0 + 1, self.z1)
                 if (x, z) not in self.taken and self.b.empty(x, self.y, z)]
        if not spots:
            return None
        cx, cz = (self.x0 + self.x1) / 2, (self.z0 + self.z1) / 2
        return min(spots, key=lambda s: (abs(s[0] - cx) + abs(s[1] - cz), s))


def furnish(room: Room, things) -> None:
    """Puts the named things in the room while there is space."""
    b, y = room.b, room.y
    st = b.style
    for thing in things:
        name, _, detail = thing.partition(":")
        if name == "table":
            spot = room.middle()
            if spot and room.x1 - room.x0 >= 3 and room.z1 - room.z0 >= 3:
                x, z = spot
                room.taken.add(spot)
                b.set(x, y, z, b.fence())
                b.set(x, y + 1, z, st.dye + "_carpet" if not detail else detail)
                for way in ("west", "east"):
                    dx = SIDES[way][0]
                    if (x + dx, z) not in room.taken and b.empty(x + dx, y, z) and b.chance(.8):
                        b.set(x + dx, y, z, b.stair(st.floor, way))
                        room.taken.add((x + dx, z))
            continue
        if name == "rug":
            for x in range(room.x0 + 1, room.x1):
                for z in range(room.z0 + 1, room.z1):
                    if b.empty(x, y, z) and B.is_full(b.get(x, y - 1, z).name):
                        edge = x in (room.x0 + 1, room.x1 - 1) or z in (room.z0 + 1, room.z1 - 1)
                        b.set(x, y, z, (st.dye if edge else st.dye2) + "_carpet")
            continue
        if name == "lamp":
            x, z = (room.x0 + room.x1) // 2, (room.z0 + room.z1) // 2
            for spot in ((x, z), (x + 1, z), (x, z + 1), (x - 1, z)):
                if B.is_full(b.get(spot[0], y + room.h, spot[1]).name) and b.empty(spot[0], y + room.h - 1, spot[1]):
                    b.lamp(spot[0], y + room.h - 1, spot[1], hanging=True)
                    break
            continue
        tall = name in ("shelf", "shelves", "banner", "pots", "stack", "oven", "tank", "logs")
        spot = room.place(tall=tall, wide=2 if name in ("double", "counter", "shelves") else 1,
                          corner=name in ("bed", "stack", "plant"))
        if spot is None:
            continue
        x, z, way = spot
        side = SIDES[CLOCKWISE[way]]
        x2, z2 = x + side[0], z + side[2]
        if name == "bed":
            for turn in (way, CLOCKWISE[way], COUNTER[way]):
                hx, hz = x + SIDES[turn][0], z + SIDES[turn][2]
                if (hx, hz) not in room.taken and b.empty(hx, y, hz) and \
                        room.x0 <= hx <= room.x1 and room.z0 <= hz <= room.z1:
                    b.bed(hx, y, hz, OPPOSITE[turn], detail)
                    room.taken.add((hx, hz))
                    break
        elif name == "chest":
            b.chest(x, y, z, way, detail)
        elif name == "barrel":
            b.barrel(x, y, z, "up", detail)
        elif name == "stack":
            b.barrel(x, y, z, way, detail)
            b.set(x, y + 1, z, State("barrel", (("facing", "up"),)))
        elif name == "shelf":
            for dy in range(min(room.h, 3)):
                b.set(x, y + dy, z, detail or "bookshelf")
        elif name == "shelves":
            for px, pz in ((x, z), (x2, z2)):
                for dy in range(min(room.h, 3)):
                    b.set(px, y + dy, pz, detail or "bookshelf")
        elif name == "logs":
            for dy in range(2):
                b.set(x, y + dy, z, b.post("x" if way in ("south", "north") else "z"))
        elif name == "counter":
            for px, pz in ((x, z), (x2, z2)):
                b.set(px, y, pz, b.stair(st.floor, OPPOSITE[way], "top"))
            b.set(x, y + 1, z, detail or "potted_" + b.rng.choice(("poppy", "fern", "dandelion")))
        elif name == "plant":
            b.set(x, y, z, b.state("composter[level=0]") if detail == "composter" else
                  State("potted_" + (detail or b.rng.choice(("fern", "azalea_bush", "bamboo", "red_tulip")))))
        elif name == "banner":
            b.set(x, y + 1, z, State((detail or st.dye) + "_wall_banner", (("facing", way),)))
        elif name == "pots":
            b.set(x, y, z, State("decorated_pot", (("facing", way),)))
        elif name == "oven":
            b.set(x, y, z, State(detail or "furnace", (("facing", way),)))
            b.set(x, y + 1, z, State("smoker" if detail != "smoker" else "furnace", (("facing", way),)))
        elif name == "tank":
            b.set(x, y, z, "water_cauldron[level=3]")
            b.set(x, y + 1, z, State("tripwire_hook", (("facing", way),)))
        elif name == "seat":
            b.set(x, y, z, b.stair(st.floor, OPPOSITE[way]))
        elif name == "anvil":
            b.set(x, y, z, State(b.rng.choice(("anvil", "chipped_anvil")), (("facing", CLOCKWISE[way]),)))
        elif name == "grindstone":
            b.set(x, y, z, State("grindstone", (("face", "floor"), ("facing", way))))
        elif name in ("lectern", "stonecutter", "furnace", "blast_furnace", "smoker", "loom", "ender_chest",
                      "chiseled_bookshelf"):
            b.set(x, y, z, State(name, (("facing", way),)))
        else:                              # any other block by its name
            b.set(x, y, z, thing)


# ---------------------------------------------------------------------------
# roofs
# ---------------------------------------------------------------------------
def gable(b: Build, x0, z0, x1, z1, y, roof, trim, wall, along: str = "x", over: int = 1) -> int:
    """A roof with a ridge along ``x`` or ``z``; tells the level of the ridge."""
    def put(u, h, v, block, keep=False):
        b.set(*((u, h, v) if along == "x" else (v, h, u)), block, keep)

    low, high = ("north", "south") if along == "x" else ("west", "east")
    u0, u1, v0, v1 = (x0, x1, z0, z1) if along == "x" else (z0, z1, x0, x1)
    u0, u1, a, c, h = u0 - over, u1 + over, v0 - over, v1 + over, y - 1 if over else y
    top = h
    while a <= c:
        for u in range(u0, u1 + 1):
            edge = u in (u0, u1)
            stuff = trim if edge else roof
            inside = u0 + over <= u <= u1 - over
            if a == c:
                put(u, h, a, b.slab(stuff) if stuff in B.WITH_STAIRS else B.full(stuff))
                if inside:
                    put(u, h - 1, a, B.full(stuff), keep=True)
                elif edge:
                    put(u, h - 1, a, b.slab(stuff, "top"), keep=True)
            else:
                put(u, h, a, b.stair(stuff, high))
                put(u, h, c, b.stair(stuff, low))
                if edge and over and c - a > 2:           # the edge seen from below
                    put(u, h, a + 1, b.stair(stuff, low, "top"), keep=True)
                    put(u, h, c - 1, b.stair(stuff, high, "top"), keep=True)
        for u in (u0 + over, u1 - over):                    # walls under the slope
            for v in range(a + 1, c):
                if v0 <= v <= v1:
                    put(u, h, v, b.mix(wall), keep=True)
        for u in range(u0 + over + 1, u1 - over):
            for v in range(a + 1, c):
                if v0 < v < v1:
                    put(u, h, v, "air", keep=True)
        top, a, c, h = h, a + 1, c - 1, h + 1
    return top


def hip(b: Build, x0, z0, x1, z1, y, roof, trim, over: int = 1, steep: bool = False, stop: int = 0) -> int:
    """A roof that rises from all four sides."""
    a, c, e, f, h = x0 - over, z0 - over, x1 + over, z1 + over, y - 1 if over else y
    top, first = h, True
    while a <= e and c <= f and min(e - a, f - c) >= stop:
        stuff = trim if first else roof
        if a == e or c == f:
            for x in range(a, e + 1):
                for z in range(c, f + 1):
                    b.set(x, h, z, b.slab(roof) if a != e or c != f else B.full(trim))
                    b.set(x, h - 1, z, B.full(roof), keep=True)
            top = h
            break
        for x in range(a, e + 1):
            for z in range(c, f + 1):
                if x in (a, e) or z in (c, f):
                    way = "south" if z == c else "north" if z == f else "east" if x == a else "west"
                    b.set(x, h, z, b.stair(stuff, way))
                    if steep and not first:
                        b.set(x, h, z, B.full(stuff))
                        b.set(x, h + 1, z, b.stair(stuff, way))
                elif x0 < x < x1 and z0 < z < z1:
                    b.set(x, h, z, "air", keep=True)
        rise = 2 if steep and not first else 1
        top, h, first = h + rise - 1, h + rise, False
        a, c, e, f = a + 1, c + 1, e - 1, f - 1
    return top


def flat(b: Build, x0, z0, x1, z1, y, material, trim) -> int:
    """A flat roof with a battlement or a low edge."""
    b.fill(x0, y, z0, x1, y, z1, b.aged(material))
    b.ring(x0, z0, x1, z1, y + 1, y + 1, b.slab(trim) if b.chance(.5) else B.full(trim))
    battlement(b, x0, z0, x1, z1, y + 1, trim, gap=b.rng.choice((2, 3)))
    return y + 2


def battlement(b: Build, x0, z0, x1, z1, y, material, gap: int = 2) -> None:
    """Merlons on top of four walls, the same from every corner."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                along, last = (x - x0, x1 - x0) if z in (z0, z1) else (z - z0, z1 - z0)
                b.set(x, y, z, b.mix(material) if isinstance(material, list) else B.full(material))
                if min(along, last - along) % gap == 0:
                    b.set(x, y + 1, z, b.slab(material[0][0] if isinstance(material, list) else material))


def cone(b: Build, cx, cz, r, y, roof, trim, rise: float = 1.6) -> int:
    """A pointed roof on a round tower."""
    height = max(3, round((r + 1) * rise))
    for i in range(height + 1):
        far = (r + 1.2) * (1 - i / height)
        for x in range(math.floor(cx - far), math.ceil(cx + far) + 1):
            for z in range(math.floor(cz - far), math.ceil(cz + far) + 1):
                d = math.hypot(x - cx, z - cz)
                if d <= far + .15:
                    inner = (r + 1.2) * (1 - (i + 1) / height) - .8
                    if d > inner or i >= height - 1:
                        b.set(x, y + i, z, B.full(trim if i == 0 else roof))
                    else:
                        b.set(x, y + i, z, "air", keep=True)
    b.set(round(cx), y + height, round(cz), B.full(trim))
    b.set(round(cx), y + height + 1, round(cz), "lightning_rod[facing=up]")
    return y + height + 1


def dome(b: Build, cx, cz, r, y, block, squash: float = 1.0, thick: float = .75) -> int:
    top = y
    for dy in range(0, math.ceil(r * squash) + 1):
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            for z in range(math.floor(cz - r), math.ceil(cz + r) + 1):
                d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + (dy / squash) ** 2)
                if d <= r + .35:
                    if d > r - thick:
                        b.set(x, y + dy, z, b.mix(block))
                        top = max(top, y + dy)
                    else:
                        b.set(x, y + dy, z, "air", keep=True)
    return top


# ---------------------------------------------------------------------------
# houses
# ---------------------------------------------------------------------------
def window(b: Build, x, y, z, way: str, high: int = 1, shutters: bool = True, box: bool = False) -> None:
    """Glass in a wall that looks ``way``, with shutters and a box of plants."""
    st = b.style
    dx, _, dz = SIDES[way]
    for dy in range(high):
        b.set(x, y + dy, z, st.glass)
    side = SIDES[CLOCKWISE[way]]
    if shutters:
        for s in (-1, 1):
            px, pz = x + side[0] * s + dx, z + side[2] * s + dz
            for dy in range(high):
                if b.empty(px, y + dy, pz):
                    b.set(px, y + dy, pz, State(st.floor + "_trapdoor", (
                        ("facing", way), ("half", "bottom"), ("open", "true"))))
    if box and b.empty(x + dx, y - 1, z + dz):
        b.set(x + dx, y - 1, z + dz, State(st.floor + "_trapdoor", (
            ("facing", way), ("half", "top"), ("open", "false"))))


def house(b: Build, x0, z0, x1, z1, floors: int = 1, high: int = 3, roof: str = "", lift: int = 1,
          door: bool = True, windows: bool = True, wall=None, posts: bool = True, gap: int = 0,
          stone_first: bool = False, over: int = 1) -> list[Room]:
    """A whole house from the ground to the ridge, facing south.

    ``x0 .. z1`` are the outer walls.  Every storey has ``high`` free levels.
    Tells the rooms, lowest first; ``b.top`` is the level of the ridge and
    ``b.entry`` the place in front of the door.
    """
    st = b.style
    base = b.aged(st.base)
    infill = wall or st.wall
    roof = roof or ("flat" if st.flat else b.rng.choice(("side", "side", "front", "hip")))
    b.fill(x0, 0, z0, x1, lift, z1, base)
    mid = (x0 + x1) // 2
    rooms, y = [], lift
    gap = gap or (3 if (x1 - x0) % 3 == 0 else 4 if (x1 - x0) % 4 == 0 else 3)

    def is_post(x, z):
        if x in (x0, x1) and z in (z0, z1):
            return True
        if z in (z0, z1):
            return min(x - x0, x1 - x) % gap == 0 and abs(x - mid) > 1
        return min(z - z0, z1 - z) % gap == 0 and 2 * min(z - z0, z1 - z) != z1 - z0

    for storey in range(floors):
        b.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, B.full(st.floor))
        b.fill(x0 + 1, y + 1, z0 + 1, x1 - 1, y + high, z1 - 1, "air")
        b.ring(x0, z0, x1, z1, y + 1, y + high, base if stone_first and storey == 0 else infill)
        if posts:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x in (x0, x1) or z in (z0, z1)) and is_post(x, z):
                        b.fill(x, y + 1, z, x, y + high, z, b.post())
        top = y + high + 1
        for x in range(x0, x1 + 1):                        # the beams that carry the next storey
            for z in range(z0, z1 + 1):
                if z in (z0, z1):
                    b.set(x, top, z, b.beam("x") if posts else b.mix(infill))
                elif x in (x0, x1):
                    b.set(x, top, z, b.beam("z") if posts else b.mix(infill))
        room = Room(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1, high)
        rooms.append(room)
        if storey == 0 and door:
            b.door(mid, y + 1, z1)
            room.keep(mid, z1 - 1)
            room.keep(mid, z1 - 2)
        if windows:
            for x in range(x0 + 1, x1):
                for z, way in ((z0, "north"), (z1, "south")):
                    free = abs(x - mid) > 1 or not (door and storey == 0 and way == "south")
                    centre = not is_post(x, z) and all(
                        is_post(x + s, z) or abs(x + s - mid) <= 1 and way == "south" and storey == 0 and door or
                        not is_post(x + s, z) and is_post(x + 2 * s, z) for s in (-1, 1))
                    if free and centre and not (is_post(x - 1, z) and not is_post(x + 1, z) and gap == 3):
                        window(b, x, y + 2, z, way, high=min(2, high - 2) or 1,
                               shutters=is_post(x - 1, z) or is_post(x + 1, z) or gap > 3, box=b.chance(.5))
            for z in range(z0 + 1, z1):
                for x, way in ((x0, "west"), (x1, "east")):
                    if not is_post(x, z) and (min(z - z0, z1 - z) % gap == gap // 2 or 2 * z == z0 + z1):
                        window(b, x, y + 2, z, way, high=min(2, high - 2) or 1, box=b.chance(.3))
        y = top
    for (x, py, z), state in list(b.cells.items()):        # no shutters in front of glass
        if state.name.endswith("_trapdoor") and state.get("open") == "true":
            dx, _, dz = SIDES[OPPOSITE[state.get("facing")]]
            if b.get(x + dx, py, z + dz).name == st.glass:
                b.drop(x, py, z)
    for i, room in enumerate(rooms[:-1]):
        ladder(b, room, rooms[i + 1])
    # the roof
    fill = infill
    if roof == "flat":
        b.top = flat(b, x0, z0, x1, z1, y, st.base, st.trim)
    elif roof == "hip":
        b.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, B.full(st.floor))
        b.top = hip(b, x0, z0, x1, z1, y + 1, st.roof, st.trim, over)
    else:
        b.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, B.full(st.floor))
        along = "x" if roof == "side" else "z"
        b.top = gable(b, x0, z0, x1, z1, y + 1, st.roof, st.trim, fill, along, over)
        span = (z1 - z0 if along == "x" else x1 - x0)
        if span >= 6:                                      # a window in the gable
            mz, mx = (z0 + z1) // 2, mid
            for spot in (((x0, mz), (x1, mz)) if along == "x" else ((mx, z0), (mx, z1))):
                b.set(spot[0], y + 2, spot[1], st.glass)
    b.roof_kind, b.eaves = roof, y
    if door:
        steps(b, mid, lift, z1 + 1)
        porch(b, mid, lift + 1, z1)
    b.entry = (mid, z1 + 1 + lift)
    b.keepout = (x0, z0, x1, z1)
    if b.cellar:
        cellar(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, rooms[0])
    return rooms


def steps(b: Build, x: int, lift: int, z: int, wide: int = 0) -> None:
    """Stairs from the ground up to a floor at level ``lift``."""
    for i in range(lift):
        for w in range(-wide, wide + 1):
            b.set(x + w, lift - i, z + i, b.stair(b.style.base, "north"))
            for y in range(0, lift - i):
                b.set(x + w, y, z + i, b.mix(b.aged(b.style.base)))
            for y in range(lift - i + 1, lift + 3):
                b.set(x + w, y, z + i, "air", keep=True)


def porch(b: Build, x: int, y: int, z: int) -> None:
    """Lights by the door."""
    for s in (-1, 1):
        if B.is_full(b.get(x + s, y + 1, z).name) and b.empty(x + s, y + 1, z + 1):
            b.torch(x + s, y + 1, z + 1, "south")


def ladder(b: Build, below: Room, above: Room) -> None:
    """A ladder in a back corner, with a hole in the ceiling."""
    x, z = b.rng.choice(((below.x0, below.z0), (below.x1, below.z0)))
    for y in range(below.y, above.y):
        b.set(x, y, z, "ladder[facing=south]")
        if y >= below.y and not B.is_full(b.get(x, y, z - 1).name):
            b.set(x, y, z - 1, B.full(b.style.floor))
    for room in (below, above):
        room.keep(x, z)
        room.keep(x, z + 1)


def cellar(b: Build, x0, z0, x1, z1, room: Room) -> None:
    """A vaulted store below the house, reached by a ladder."""
    st = b.style
    b.fill(x0 - 1, -5, z0 - 1, x1 + 1, -1, z1 + 1, b.aged(st.base))
    b.fill(x0, -4, z0, x1, -2, z1, "air")
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        b.fill(x, -4, z, x, -2, z, b.post())
    spots = [(x, z) for x, z in ((x0 + 1, z0), (x1 - 1, z0), (x0, z0 + 1), (x1, z0 + 1))
             if (x, z) not in room.taken and b.empty(x, room.y, z)]
    if not spots:
        spots = [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                 if (x, z) not in room.taken and b.empty(x, room.y, z) and (x in (x0, x1)) != (z == z0)]
    if not spots:
        return
    x, z = spots[0]
    way = "south" if z == z0 else "east" if x == x0 else "west"
    dx, _, dz = SIDES[OPPOSITE[way]]
    for y in range(-4, room.y):
        b.set(x, y, z, State("ladder", (("facing", way),)))
        if not B.is_full(b.get(x + dx, y, z + dz).name):
            b.set(x + dx, y, z + dz, b.mix(b.aged(st.base)))
    b.set(x, room.y - 1, z, State(st.floor + "_trapdoor", (("facing", way), ("half", "top"), ("open", "false"))))
    room.keep(x, z)
    low = Room(b, x0, z0, x1, z1, -4, 3)
    low.keep(x, z)
    low.keep(x - dx, z - dz)
    furnish(low, ["stack:village/village_plains_house", "stack:village/village_plains_house", "barrel:simple_dungeon",
                  "chest:simple_dungeon", "logs", "stack:village/village_plains_house", "cobweb", "lamp"])


def chimney(b: Build, x: int, z: int, y0: int, y1: int, material: str = "") -> None:
    """A stack with a smoking fire on top."""
    material = material or b.style.base
    for y in range(y0, y1):
        b.set(x, y, z, b.mix(b.aged(material)))
    b.set(x, y1, z, "hay_block" if b.chance(.5) and not b.style.hot else b.mix(b.aged(material)))
    b.set(x, y1 + 1, z, "campfire[lit=true,signal_fire=false]")
    for way, (dx, _, dz) in SIDES.items():
        if b.empty(x + dx, y1 + 1, z + dz):
            b.set(x + dx, y1 + 1, z + dz, State(b.style.floor + "_trapdoor", (
                ("facing", way), ("half", "bottom"), ("open", "true"))))


# ---------------------------------------------------------------------------
# outside
# ---------------------------------------------------------------------------
def ground(b: Build, x0, z0, x1, z1, rough: float = 1.6, plants: float = .16) -> None:
    """A patch of the biome's ground with an uneven edge and a few plants."""
    st, rng = b.style, b.rng
    cx, cz, rx, rz = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2 + .5, (z1 - z0) / 2 + .5
    waves = [(rng.uniform(0, 6.3), rng.randint(2, 6)) for _ in range(3)]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u, v = (x - cx) / rx, (z - cz) / rz
            far = (abs(u) ** 5 + abs(v) ** 5) ** .2
            turn = math.atan2(v, u)
            edge = 1 - rough * .035 * (1 + sum(math.sin(turn * n + p) for p, n in waves) / 1.5)
            if far > edge or (x, 0, z) in b.cells:
                continue
            block = st.ground
            if st.key == "deep_dark" and rng.random() < .3:
                block = "sculk"
            elif st.family == "basalt" and rng.random() < .3:
                block = "basalt"
            elif st.ground == "stone" and rng.random() < .25:
                block = rng.choice(("andesite", "gravel", "cobblestone"))
            elif st.family == "nether_wastes" and rng.random() < .03:
                block = "magma_block"
            b.set(x, 0, z, block)
            if st.plants and rng.random() < plants and (x, 1, z) not in b.cells:
                plant(b, x, 1, z, rng.choice(st.plants))


def plant(b: Build, x, y, z, name: str) -> None:
    """A plant, if its soil and its space allow it."""
    if name in ("large_fern", "tall_grass", "rose_bush", "peony", "lilac", "sunflower"):
        if not b.empty(x, y + 1, z):
            return
        for half, dy in (("lower", 0), ("upper", 1)):
            b.set(x, y + dy, z, State(name, (("half", half),)))
    elif name == "pink_petals":
        b.set(x, y, z, State(name, (("facing", b.rng.choice(list(SIDES))),
                                    ("flower_amount", str(b.rng.randint(1, 4))))))
    elif name == "sweet_berry_bush":
        b.set(x, y, z, State(name, (("age", str(b.rng.randint(1, 3))),)))
    elif name == "cactus":
        if all(b.empty(x + dx, y + i, z + dz) for dx, _, dz in SIDES.values() for i in range(2)):
            b.set(x, y, z, name)
            if b.chance(.6):
                b.set(x, y + 1, z, name)
    else:
        b.set(x, y, z, name)


def path(b: Build, x, z0, z1, wide: int = 0) -> None:
    """A trodden way from the door to the edge."""
    for z in range(z0, z1 + 1):
        for w in range(-wide, wide + 1):
            if (x + w, 0, z) in b.cells and b.get(x + w, 0, z).name == b.style.ground and \
                    (w == 0 or b.chance(.75)):
                b.set(x + w, 0, z, b.style.path)
                b.set(x + w, 1, z, "air")


def free(b: Build, x, z, r: int = 0, high: int = 4) -> bool:
    """Whether there is ground with nothing on it."""
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if (x + dx, 0, z + dz) not in b.cells or not B.is_full(b.get(x + dx, 0, z + dz).name):
                return False
            for y in range(1, high + 1):
                near = b.get(x + dx, y, z + dz).name
                if near != "air" and near not in B.PLANTS:
                    return False
    return True


def lamp_post(b: Build, x, z, high: int = 3) -> None:
    b.set(x, 1, z, b.fence(b.style.base) if b.style.floor in ("bamboo",) else b.fence())
    for y in range(2, high):
        b.set(x, y, z, b.fence())
    b.lamp(x, high, z)


def tree(b: Build, x, z, y: int = 1, high: int = 5) -> None:
    """A small tree of the biome."""
    trunk, crown = b.style.tree
    rng = b.rng
    if b.style.key in LANDMARKS:
        LANDMARKS[b.style.key](b, x, z, y)
        return
    if trunk == "poplar":
        crown = rng.choice(("orange_poplar", "red_poplar", "yellow_poplar"))
    if trunk == "mushroom":
        red = rng.random() < .5
        for i in range(high - 1):
            b.set(x, y + i, z, "mushroom_stem")
        cap = "red_mushroom_block" if red else "brown_mushroom_block"
        top = y + high - 1
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                edge = max(abs(dx), abs(dz)) == 2
                corner = abs(dx) == 2 and abs(dz) == 2
                if red and edge and not corner:
                    b.set(x + dx, top - 1, z + dz, cap, keep=True)
                elif not corner and (not red or not edge):
                    b.set(x + dx, top, z + dz, cap, keep=True)
        return
    leaf = "azalea_leaves" if crown == "azalea" else B.leaves(crown)
    top = y + high
    if trunk == "spruce":
        for i, r in enumerate((0, 1, 1, 2, 1, 2)):
            _crown(b, x, top + 1 - i, z, r, leaf, .15)
    elif trunk == "acacia":
        _crown(b, x, top, z, 2, leaf, .1)
        _crown(b, x, top + 1, z, 1, leaf, 0)
    else:
        for dy, r in ((-2, 2), (-1, 2), (0, 1), (1, 1)):
            _crown(b, x, top + dy, z, r, leaf, .5 if dy != 1 else 1)
    for i in range(high):
        b.set(x, y + i, z, b.post("y", trunk))
    if trunk in ("crimson", "warped"):
        b.set(x + 1, top - 2, z + 1, "shroomlight")


def _cactus(b: Build, x, z, y) -> None:
    for i in range(b.rng.randint(2, 4)):
        b.set(x, y + i, z, "cactus")


def _boulder(b: Build, x, z, y) -> None:
    for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)):
        for i in range(b.rng.randint(1, 2) + (dx == dz == 0)):
            b.set(x + dx, y + i, z + dz, b.rng.choice(("stone", "andesite", "cobblestone")), keep=True)


def _palm(b: Build, x, z, y) -> None:
    high = b.rng.randint(4, 6)
    b.fill(x, y, z, x, y + high - 1, z, "jungle_log[axis=y]")
    b.set(x, y + high, z, "jungle_leaves")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(x + dx, y + high, z + dz, "jungle_leaves", keep=True)
        b.set(x + 2 * dx, y + high - 1, z + 2 * dz, "jungle_leaves", keep=True), b.set(x + 2 * dx, y + high, z + 2 * dz, "jungle_leaves", keep=True)


def _stalagmite(b: Build, x, z, y) -> None:
    for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        high = b.rng.randint(1, 2) + 2 * (dx == dz == 0)
        if dx == dz == 0 or b.chance(.6):
            b.fill(x + dx, y, z + dz, x + dx, y + high - 1, z + dz, "dripstone_block")
            b.set(x + dx, y + high, z + dz, "pointed_dripstone[thickness=tip,vertical_direction=up]")


def _sculk(b: Build, x, z, y) -> None:
    """A patch of sculk around a catalyst, as in the deep dark."""
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if dx * dx + dz * dz < 6 and b.get(x + dx, y - 1, z + dz).name in ("deepslate", "sculk"):
                b.set(x + dx, y - 1, z + dz, "sculk")
    b.set(x, y, z, "sculk_catalyst")
    for dx, dz, what in ((1, 1, "sculk_sensor"), (-1, 1, "sculk_shrieker"), (-1, -1, "sculk"), (1, -1, "sculk_sensor")):
        if b.chance(.7) and b.get(x + dx, y - 1, z + dz).name == "sculk":
            b.set(x + dx, y, z + dz, what, keep=True)


def _sulfur(b: Build, x, z, y) -> None:
    for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        high = b.rng.randint(1, 2) + 2 * (dx == dz == 0)
        if dx == dz == 0 or b.chance(.6):
            b.fill(x + dx, y, z + dz, x + dx, y + high - 1, z + dz, b.rng.choice(("sulfur", "sulfur", "cinnabar")))
            b.set(x + dx, y + high, z + dz, "sulfur_spike[thickness=tip,vertical_direction=up]")


def _icicle(b: Build, x, z, y) -> None:
    """A spike of packed ice."""
    high = b.rng.randint(4, 6)
    for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        b.fill(x + dx, y, z + dz, x + dx, y + (high if dx == dz == 0 else b.rng.randint(0, 2)), z + dz, "packed_ice")


def _burning(b: Build, x, z, y) -> None:
    b.set(x, y, z, "netherrack"), b.set(x + 1, y, z, "netherrack"), b.set(x, y, z + 1, "magma_block")
    b.set(x, y + 1, z, "netherrack"), b.set(x, y + 2, z, "fire"), b.set(x + 1, y + 1, z, "fire")


def _bones(b: Build, x, z, y) -> None:
    """Ribs that stick out of the soul soil."""
    for dx in (-1, 1):
        b.fill(x + 2 * dx, y, z, x + 2 * dx, y + 2, z, "bone_block[axis=y]")
        b.set(x + dx, y + 3, z, "bone_block[axis=x]")
    b.set(x, y + 3, z, "bone_block[axis=z]")


def _basalt(b: Build, x, z, y) -> None:
    for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0)):
        b.fill(x + dx, y, z + dz, x + dx, y + b.rng.randint(0, 2) + 3 * (dx == dz == 0), z + dz, "basalt[axis=y]")


def _chorus(b: Build, x, z, y) -> None:
    """A chorus plant: a stem that forks at the top."""
    if b.get(x, y - 1, z).name != "end_stone":
        return
    high = b.rng.randint(2, 4)
    ways = b.rng.sample(("north", "south", "east", "west"), b.rng.randint(1, 3))
    piece = lambda *open_: State("chorus_plant", tuple(  # noqa: E731
        (side, str(side in open_).lower()) for side in ("down", "east", "north", "south", "up", "west")))
    for i in range(high):
        b.set(x, y + i, z, piece("down", "up"))
    b.set(x, y + high, z, piece("down", *ways))
    for way in ways:
        dx, _, dz = B.SIDES[way]
        more = b.rng.randint(0, 1)
        b.set(x + dx, y + high, z + dz, piece(B.OPPOSITE[way], "up"))
        for i in range(more):
            b.set(x + dx, y + high + 1 + i, z + dz, piece("down", "up"))
        b.set(x + dx, y + high + 1 + more, z + dz, "chorus_flower[age=5]")


# What stands by a building where no tree grows.
LANDMARKS = {"desert": _cactus, "badlands": _cactus, "mountains": _boulder, "beach": _palm, "ocean": _palm, "dripstone": _stalagmite,
             "deep_dark": _sculk, "nether_wastes": _burning, "soul_valley": _bones, "basalt": _basalt, "end": _chorus,
             "stony_shore": _boulder, "warm_ocean": _palm, "frozen_ocean": _icicle, "ice_spikes": _icicle, "sulfur_caves": _sulfur, "ice_caves": _icicle, "eroded_badlands": _cactus}


def _crown(b, x, y, z, r, leaf, bare) -> None:
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if r and abs(dx) == r and abs(dz) == r and b.rng.random() < bare + (.35 if r > 1 else 0):
                continue
            b.set(x + dx, y, z + dz, leaf, keep=True)


def surroundings(b: Build, margin: int = 2, trees: int = 0, lamps: int = 1, front: int = 1) -> None:
    """Ground around what is built, a path, lights and trees, within the limit."""
    x0, _, z0, x1, _, z1 = b.bounds()
    wide = lambda low, high, more: max(0, min(more, (LIMIT - (high - low + 1)) // 2))  # noqa: E731
    mx, mz = wide(x0, x1, margin), wide(z0, z1, margin)
    ground(b, x0 - mx, z0 - mz, x1 + mx, z1 + mz)
    if getattr(b, "entry", None):
        ex, ez = b.entry
        path(b, ex, ez, z1 + mz, front)
    spots = [(x, z) for x in range(x0 - mx, x1 + mx + 1) for z in range(z0 - mz, z1 + mz + 1)]
    b.rng.shuffle(spots)
    door = getattr(b, "entry", None)
    for x, z in spots:
        if door and abs(x - door[0]) < 4 and z >= door[1] - 1:        # branches would close the way in
            continue
        if trees and free(b, x, z, 1, 7) and x0 - mx + 2 <= x <= x1 + mx - 2 and z0 - mz + 2 <= z <= z1 + mz - 2:
            tree(b, x, z)
            trees -= 1
    if getattr(b, "entry", None):
        for s in b.rng.sample((-1, 1), 2)[:lamps]:
            x, z = b.entry[0] + 2 * s, z1 + mz - 1
            for zz in (z, z - 1):
                if free(b, x, zz, 0, 3):
                    lamp_post(b, x, zz)
                    break


