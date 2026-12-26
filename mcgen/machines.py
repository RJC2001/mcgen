"""Things of redstone, water and rails that work once they are in the game."""

from __future__ import annotations

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import battlement, furnish, house, surroundings
from .shapes import shell, sign


def wire(b: Build, cells) -> None:
    """Redstone dust along the cells, each joined to its neighbours."""
    cells = set(cells)
    for x, y, z in cells:
        met = {}
        for way, (dx, _, dz) in B.SIDES.items():
            near = b.get(x + dx, y, z + dz)
            met[way] = "side" if (x + dx, y, z + dz) in cells or (x + dx, y - 1, z + dz) in cells or \
                near.name == "observer" and near.get("facing") == way else \
                "up" if (x + dx, y + 1, z + dz) in cells else "none"
        ways = [w for w, v in met.items() if v != "none"]
        if len(ways) == 1:                 # a line goes straight on
            met[B.OPPOSITE[ways[0]]] = "side"
        elif not ways:
            met = dict.fromkeys(met, "side")
        b.set(x, y, z, sign("redstone_wire", power=0, **met))


@kind("auto_farm")
def auto_farm(b: Build) -> None:
    """Sugar cane that is cut by pistons as soon as it is three high."""
    st = b.style
    n, rows = b.pick(4, 7, 7), b.pick(1, 1, 2)
    base = B.full(st.base)
    for r in range(rows):
        z = r * 7
        b.fill(-1, 0, z - 2, n + 1, 1, z + 3, base)
        b.fill(-1, 2, z - 2, n + 1, 6, z + 3, "air")
        for x in range(0, n + 1):
            b.set(x, 1, z + 1, "dirt")
            b.fill(x, 2, z + 1, x, 3, z + 1, "sugar_cane")
            b.set(x, 1, z + 2, "water" if x == 0 else sign("water", level=x))
            b.set(x, 2, z, base), b.set(x, 3, z, "piston[facing=south,extended=false]")
            b.set(x, 4, z, "observer[facing=south,powered=false]")
            b.fill(x, 2, z - 1, x, 3, z - 1, base)
            b.fill(x, 2, z + 3, x, 4, z + 3, "glass")
            b.set(x, 5, z + 1, "glass"), b.set(x, 5, z + 2, "glass"), b.set(x, 5, z, base), b.set(x, 5, z + 3, "glass")
        wire(b, [(x, 4, z - 1) for x in range(0, n + 1)])
        for x in (-1, n + 1):
            b.fill(x, 2, z, x, 5, z + 3, base), b.fill(x, 2, z - 1, x, 3, z - 1, base)
        for x in (-1, n + 1):
            b.fill(x, 6, z, x, 6, z + 3, b.slab(st.roof))
        b.set(n, 0, z + 2, "hopper[facing=south,enabled=true]")
        b.set(n, 0, z + 3, "chest[facing=south]"), b.set(n, 1, z + 3, "glass")
        b.fill(n - 1, 0, z + 4, n + 1, 0, z + 4, base), b.set(n, 0, z + 4, "air")
        b.set(n, -1, z + 4, base)
        b.lamp(-1, 7, z), b.lamp(n + 1, 7, z)
    b.entry = None
    surroundings(b, 2)


@kind("smelter")
def smelter(b: Build) -> None:
    """Furnaces that hoppers fill and empty."""
    st = b.style
    n = b.pick(2, 3, 5)
    w = n * 2 + 2
    rooms = house(b, 0, 0, w, 7, 1, 5, "side", lift=1)
    room = rooms[0]
    for i in range(n):
        x = 2 + i * 2
        b.set(x, 2, 3, "chest[facing=south]"), b.set(x, 2, 2, "hopper[facing=south,enabled=true]")     # what comes out
        b.set(x, 3, 2, "furnace[facing=south,lit=false]" if i % 3 != 2 else "blast_furnace[facing=south,lit=false]")
        b.set(x, 4, 2, "hopper[facing=down,enabled=true]"), b.set(x, 5, 2, "chest[facing=south]")        # what goes in
        b.set(x, 3, 1, "hopper[facing=south,enabled=true]"), b.set(x, 4, 1, "barrel[facing=up]"), b.set(x, 2, 1, B.full(st.base))  # fuel
        for dz in (1, 2, 3):
            room.keep(x, dz)
    for x in range(1, w):
        room.keep(x, 1), room.keep(x, 2)
        b.set(x, 2, 2, B.full(st.base), keep=True), b.set(x, 2, 1, B.full(st.base), keep=True)
        b.set(x, 3, 2, B.full(st.base), keep=True)
    b.set(1, 2, 3, b.stair(st.base, "north"))
    room.keep(1, 3)
    furnish(room, ["crafting_table", "chest:village/village_weaponsmith", "lamp", "anvil"])
    surroundings(b, 2)


@kind("bubble_lift")
def bubble_lift(b: Build) -> None:
    """Two shafts of water: bubbles lift in one and pull down in the other."""
    st = b.style
    h = b.pick(10, 16, 24)
    stone = b.aged(st.stone)
    b.fill(-3, 0, -3, 3, 0, 4, stone)
    b.fill(-3, 1, -3, 3, h, 0, stone)      # the shafts are set in a wall of stone
    for x, bed, drag in ((-1, "soul_sand", False), (1, "magma_block", True)):
        b.set(x, 0, -1, bed)
        for y in range(1, h + 1):
            b.set(x, y, -1, sign("bubble_column", drag=drag))
            if y > 2 and y < h:
                b.set(x, y, 0, "light_blue_stained_glass" if x < 0 else "orange_stained_glass")
        b.door(x, 1, 0, "north")
        b.set(x, 3, 0, B.full(st.stone))
        b.set(x, 4, 1, State(("light_blue" if x < 0 else "orange") + "_wall_banner", (("facing", "south"),))) if h > 12 else None
    b.fill(-3, h, -3, 3, h, 3, B.full(st.floor))                            # the deck above
    for x in (-1, 1):
        b.set(x, h, -1, sign("bubble_column", drag=x > 0))
    b.fill(-3, h + 1, -3, 3, h + 3, 3, "air")
    for x in (-3, 3):
        b.fill(x, 1, 3, x, h - 1, 3, b.post())
        for z in (-3, 3):
            b.fill(x, h + 1, z, x, h + 3, z, b.post())
    b.ring(-3, -3, 3, 3, h + 1, h + 1, b.fence(), keep=True)
    b.fill(-4, h + 4, -4, 4, h + 4, 4, b.slab(st.roof)), b.fill(-2, h + 4, -2, 2, h + 4, 2, B.full(st.roof))
    b.fill(-2, h + 5, -2, 2, h + 5, 2, b.slab(st.roof)), b.lamp(0, h + 3, 1, hanging=True)
    b.chest(0, h + 1, 2, "north", "village/village_plains_house")
    b.torch(0, 3, 1, "south")
    b.entry = (0, 5)
    surroundings(b, 2)


@kind("night_light")
def night_light(b: Build) -> None:
    """A tower whose lamps go on by themselves at dusk."""
    st = b.style
    h, r = b.pick(9, 14, 21), b.pick(1, 2, 2)
    b.fill(-r - 1, 0, -r - 1, r + 1, 0, r + 1, B.full(st.base))
    b.fill(-r, 1, -r, r, h, r, b.aged(st.stone))
    for y in range(3, h - 2, 5):
        for dx, _, dz in B.SIDES.values():
            b.set(dx * r, y, dz * r, B.full(st.accent))
    b.fill(-r - 1, h, -r - 1, r + 1, h, r + 1, B.full(st.trim))
    q = r + 1
    for x in range(-q, q + 1):             # lamps, each with its own daylight sensor
        for z in range(-q, q + 1):
            if max(abs(x), abs(z)) == q:
                b.set(x, h + 1, z, "redstone_lamp[lit=false]" if (x + z) % 2 == 0 else B.full(st.trim))
                b.set(x, h + 2, z, "daylight_detector[inverted=true,power=0]" if (x + z) % 2 == 0 else b.slab(st.trim))
            else:
                b.set(x, h + 1, z, B.full(st.stone))
    top = h + 2
    for i in range(q):
        for x in range(-q + 1 + i, q - i):
            for z in range(-q + 1 + i, q - i):
                b.set(x, top + i, z, B.full(st.roof))
    b.set(0, top + q, 0, "lightning_rod[facing=up]")
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):                      # and lamps along the way
        x, z = dx * (r + 4), dz * (r + 4)
        b.set(x, 0, z, B.full(st.base)), b.fill(x, 1, z, x, 3, z, b.fence())
        b.set(x, 4, z, "redstone_lamp[lit=false]"), b.set(x, 5, z, "daylight_detector[inverted=true,power=0]")
    b.entry = (0, r + 2)
    surroundings(b, 2, lamps=0)


@kind("vault_door")
def vault_door(b: Build) -> None:
    """A treasury behind a door of iron that pistons push shut."""
    st = b.style
    deep = b.pick(5, 7, 10)
    wall = b.aged(st.stone if st.stone not in B.WOODS else st.base)
    x0, x1 = (-5, 6) if b.size != "small" else (-4, 5)
    b.fill(x0, 0, -deep, x1, 0, 1, B.full(st.base))
    b.fill(x0, 1, -deep, x1, 5, 0, wall)
    room = shell(b, x0, 0, -deep, x1, 5, -2, wall, B.full(st.base), B.full(st.stone))
    b.fill(x0 + 1, 1, -1, x1 - 1, 3, -1, wall)
    b.fill(0, 1, -2, 1, 2, 0, "air")
    for y in (1, 2):
        b.set(-2, y, 0, "sticky_piston[facing=east,extended=false]"), b.set(-1, y, 0, "iron_block")
        b.set(3, y, 0, "sticky_piston[facing=west,extended=false]"), b.set(2, y, 0, "iron_block")
        for x in (-3, 4):
            b.set(x, y, 0, B.full(st.stone))
    b.fill(-3, 3, 0, 4, 3, 0, B.full(st.stone))
    b.fill(-3, 4, -1, 4, 4, -1, "air")
    for x in (-3, 4):
        b.set(x, 3, 0, "air"), b.set(x, 4, 0, "air")
    for x in (-2, 3):                      # stone here would keep the pistons powered
        b.set(x, 3, -1, "glass")
    wire(b, [(x, 4, -1) for x in range(-3, 5)] + [(-3, 3, 0), (4, 3, 0)])
    b.fill(-2, 4, 0, 3, 4, 0, B.full(st.stone))
    b.set(0, 4, 1, sign("lever", face="wall", facing="south", powered=False))
    b.set(1, 4, -2, B.full(st.stone)), b.set(1, 4, -3, sign("lever", face="wall", facing="north", powered=False))
    for x in (0, 1):
        for z in range(-deep + 1, -1):
            room.keep(x, z)
    battlement(b, x0, -deep, x1, 0, 6, st.trim if st.trim not in B.WOODS else st.stone)
    furnish(room, ["chest:stronghold_corridor", "gold_block", "chest:simple_dungeon", "chest:village/village_weaponsmith", "iron_block", "emerald_block",
                   "gold_block", "lapis_block", "barrel:simple_dungeon", "chest:buried_treasure"][:b.pick(4, 7, 10)])
    b.set(0, 1, -deep + 1, "gold_block"), b.set(1, 1, -deep + 1, "gold_block"), b.set(0, 2, -deep + 1, "candle[candles=4,lit=true]")
    b.torch(-1, 3, 1, "south"), b.torch(2, 3, 1, "south")
    b.entry = (0, 2)
    surroundings(b, 2)


@kind("arrow_trap")
def arrow_trap(b: Build) -> None:
    """A corridor with strings across it: arrows for whoever is after the chest."""
    st = b.style
    long = b.pick(9, 14, 22)
    wall = b.aged(st.stone if st.stone not in B.WOODS else st.base)
    b.fill(0, 0, -long, 4, 5, 0, wall)
    b.fill(1, 1, -long + 1, 3, 3, 0, "air")
    b.fill(1, 1, 0, 3, 4, 0, wall), b.fill(2, 1, 0, 2, 2, 0, "air")
    for z in range(-4, -long + 3, -4 if b.size != "large" else -3):
        b.set(0, 1, z, B.full(st.stone)), b.set(4, 1, z, B.full(st.stone))
        for x, way in ((1, "east"), (3, "west")):
            b.set(x, 1, z, sign("tripwire_hook", facing=way, attached=True, powered=False))
        b.set(2, 1, z, sign("tripwire", attached=True, disarmed=False, powered=False, east=True, west=True, north=False, south=False))
        for x, way in ((0, "east"), (4, "west")):
            b.set(x, 2, z, sign("dispenser", facing=way, triggered=False))
            b.data[x, 2, z] = {"id": "minecraft:dispenser", "Items": [
                {"Slot": i, "id": "minecraft:arrow", "count": 16} for i in range(2)]}
        if b.chance(.5):
            b.set(b.rng.choice((1, 3)), 3, z + 1, "cobweb")
    for z in range(-2, -long + 2, -5):
        b.torch(1, 3, z, "east")
    b.set(1, 1, -long + 1, "skeleton_skull[rotation=2]")
    b.chest(2, 1, -long + 1, "south", "jungle_temple"), b.set(3, 1, -long + 1, "gold_block" if b.size == "large" else "decorated_pot[facing=south]")
    for x in (0, 4):                       # a portal like a temple's
        b.fill(x, 1, 1, x, 4, 1, B.full(st.stone))
    b.fill(0, 5, 1, 4, 5, 1, b.slab(st.stone)), b.fill(-1, 6, -long, 5, 6, 1, b.slab(st.stone if st.stone not in B.WOODS else st.base))
    b.fill(1, 6, -long + 1, 3, 6, 0, B.full(st.stone)), b.fill(1, 7, -long + 1, 3, 7, 0, b.slab(st.stone))
    b.entry = (2, 2)
    surroundings(b, 3)


@kind("roller_coaster")
def roller_coaster(b: Build) -> None:
    """A loop of rails over hills, with a cart at the station."""
    st = b.style
    w, d, h = b.pick((14, 8, 4), (21, 12, 7), (28, 16, 11))
    frame = B.full(st.floor)

    def lay(x, y, z, shape, power=False):
        b.set(x, y - 1, z, "redstone_block" if power else frame)
        b.set(x, y, z, sign("powered_rail", powered=True, shape=shape) if power else sign("rail", shape=shape))
        if (x + z) % 4 == 0:
            for yy in range(1, y - 1):
                b.set(x, yy, z, b.fence(), keep=True)
    # the long sides are lists of heights; a cart climbs one step at a time
    back = [1]
    peaks, goal = [h, 2, max(3, h * 2 // 3), 2] if w > 14 else [h, 2], 0
    while len(back) < w - 1:
        y = back[-1]
        if goal < len(peaks) and y == peaks[goal]:
            goal += 1
            if goal % 2 == 0 and goal < len(peaks):                        # rails need a flat piece in a valley
                back.append(y)
        aim = peaks[goal] if goal < len(peaks) else 1
        left = w - 1 - len(back)
        if y - 1 >= left:
            aim = 1
        back.append(y + (aim > y) - (aim < y))
    back[-1] = 1
    for i in range(len(back) - 1, 0, -1):  # no step higher than one
        if back[i - 1] > back[i] + 1:
            back[i - 1] = back[i] + 1
    for i, y in enumerate(back):
        x = i + 1
        nxt = back[i + 1] if i + 1 < len(back) else 1
        prev = back[i - 1] if i else 1
        shape = "ascending_east" if nxt > y else "ascending_west" if prev > y else "east_west"
        lay(x, y + 1, 0, shape, power=shape != "east_west" and (shape == "ascending_east" or i % 3 == 0))
    for x, z, shape in ((0, 0, "south_east"), (w, 0, "south_west"), (w, d, "north_west"), (0, d, "north_east")):
        lay(x, 2, z, shape)
    for z in range(1, d):
        lay(0, 2, z, "north_south", z % 4 == 2), lay(w, 2, z, "north_south", z % 4 == 2)
    for x in range(1, w):
        lay(x, 2, d, "east_west", x % 5 == 2 or x == w // 2)
    m = w // 2                             # the station
    b.fill(m - 3, 1, d - 3, m + 3, 1, d - 1, B.full(st.base))
    for x in (m - 3, m + 3):
        b.fill(x, 2, d - 3, x, 5, d - 3, b.post()), b.fill(x, 2, d + 1, x, 5, d + 1, b.post()), b.fill(x, 0, d + 1, x, 1, d + 1, b.post())
    b.fill(m - 4, 6, d - 4, m + 4, 6, d + 2, b.slab(st.roof)), b.fill(m - 3, 6, d - 3, m + 3, 6, d + 1, B.full(st.roof))
    b.set(m, 5, d - 2, B.full(st.roof)), b.lamp(m, 4, d - 2, hanging=True)
    b.fill(m - 1, 1, d - 4, m + 1, 1, d - 4, b.stair(st.base, "south"))
    b.set(m - 2, 2, d - 3, "barrel[facing=up]"), b.set(m + 2, 2, d - 3, b.stair(st.floor, "north"))
    b.set(m - 3, 2, d - 1, b.fence()), b.set(m + 3, 2, d - 1, b.fence())
    b.entity(m, 2, d, "minecart")
    b.entry = None
    surroundings(b, 1)


