"""More redstone that works: gates, bridges, locks and small farms."""

from __future__ import annotations

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import battlement, surroundings
from .shapes import shell, sign
from .works import _byte, button, lever, sliding_bridge, sliding_gate, wire

HOME = "village/village_plains_house"


@kind("piston_gate")
def piston_gate(b: Build) -> None:
    """A wall with a gate that a lever moves."""
    st = b.style
    n = b.pick(6, 9, 12)
    stone = b.aged(st.stone)
    b.fill(-n, 0, -1, n + 1, 5, 1, stone)
    sliding_gate(b, 0, 0, stone, B.full(st.accent))
    b.fill(-n, 5, -1, n + 1, 5, 1, B.full(st.stone))
    for x in range(-n, n + 2):
        if x % 2 == 0:
            b.set(x, 6, 1, B.full(st.stone)), b.set(x, 6, -1, B.full(st.stone))
    b.fill(0, 0, -2, 1, 0, 2, B.full(st.base))
    if b.size != "small":
        for x0, x1 in ((-n - 2, -n + 2), (n - 1, n + 3)):
            h = b.pick(0, 8, 12)
            b.fill(x0, 0, -2, x1, h, 2, stone), b.fill(x0 + 1, 1, -1, x1 - 1, 5, 1, "air"), b.fill(x0 + 1, 7, -1, x1 - 1, h - 1, 1, "air")
            m = (x0 + x1) // 2
            b.fill(m, 1, 2, m, 2, 2, "air"), b.door(m, 1, 2, "north")
            for y in range(1, h + 1):
                b.set(m, y, -1, "ladder[facing=south]")
            battlement(b, x0, -2, x1, 2, h + 1, st.stone), b.chest(x0 + 1, 1, 0, "east", HOME), b.torch(x1 - 1, 3, 0, "west")
    for x in (-1, 2):
        b.torch(x, 2, 2, "south") if b.empty(x, 2, 2) else None
    b.entry = (0, 3)
    surroundings(b, 2)


@kind("vanishing_bridge")
def vanishing_bridge(b: Build) -> None:
    """A bridge without a middle, until somebody moves the lever."""
    st = b.style
    n, y = b.pick(7, 10, 14), b.pick(2, 3, 5)
    beam, wet = B.full(st.stone), "lava" if st.hot else "water"
    for x in range(-6, 7):                 # a moat
        for z in range(-n + 3, n - 1):
            edge = abs(x) == 6 or z in (-n + 3, n - 2)
            b.set(x, 0, z, st.ground if edge else wet), b.set(x, -1, z, st.under if st.under not in B.FALLING else "stone")
    sliding_bridge(b, 0, y, B.full(st.floor), beam, b.fence())
    for s, z0 in ((-1, -6), (1, 7)):
        for i in range(0, n - 4):
            z, h = z0 + s * i, y - max(0, i - (n - 5 - y))
            if h < 1:
                break
            b.fill(-2, 0, z, 2, h - 1, z, beam)
            for x in range(-2, 3):
                b.set(x, h, z, B.full(st.floor) if h == y else b.stair(st.stone, "south" if s < 0 else "north"))
            for x in (-3, 3):
                b.fill(x, 0, z, x, h, z, beam), b.set(x, h + 1, z, b.fence())
    for z in (-6, 7):
        for x in (-3, 3):
            b.fill(x, y + 1, z, x, y + 2, z, b.fence()), b.lamp(x, y + 3, z)
    b.entry = (0, max(p[2] for p in b.cells) + 1)
    surroundings(b, 2)


@kind("code_lock")
def code_lock(b: Build) -> None:
    """A room whose iron door opens only when the right levers are down.

    Behind every lever that must be down a torch burns until it is; one that must be up feeds a repeater.
    Any power in the line behind them puts out the last torch, and only that one opens the door.
    """
    st = b.style
    n = b.pick(3, 4, 6)
    stone, whole = b.aged(st.stone), B.full(st.stone)
    code = [b.chance(.5) for _ in range(n)]
    if not any(code):
        code[b.rng.randrange(n)] = True
    w, d = n + 5, b.pick(7, 8, 10)
    b.fill(0, 0, -d, w, 0, 4, B.full(st.base))
    shell(b, 0, 0, -d, w, 5, 0, stone, B.full(st.floor), whole)
    b.fill(1, 1, -4, w, 5, 0, stone)       # the lock sits in the thick wall
    for i, down in enumerate(code):
        x = 4 + i
        lever(b, x, 2, 1), b.set(x, 2, 0, "polished_andesite"), b.set(x, 1, -1, whole), b.set(x, 3, -1, whole)
        b.set(x, 2, -1, "redstone_wall_torch[facing=north,lit=true]" if down else "repeater[facing=south,delay=1,locked=false,powered=false]")
        b.set(x, 0, 3, "lime_concrete" if down else "red_concrete")                # the answer, for those who look
    b.fill(2, 1, -2, w - 1, 1, -2, whole)
    b.fill(3, 3, -2, w - 1, 3, -2, "air")
    wire(b, [(x, 2, -2) for x in range(3, 4 + n)])
    b.set(2, 2, -2, whole), b.set(2, 3, -2, "redstone_torch[lit=false]"), b.set(2, 4, -2, whole)
    b.fill(1, 3, -2, 1, 3, 0, whole)       # dust above the door
    wire(b, [(1, 4, z) for z in (-2, -1, 0)])
    b.fill(0, 4, 1, 2, 4, 1, b.slab(st.stone)), b.set(1, 4, 1, whole)
    b.fill(1, 1, -4, 1, 2, 0, "air")
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(1, 1 + dy, 0, State("iron_door", (("facing", "north"), ("half", half), ("hinge", "left"), ("open", "false"))))
    b.set(1, 1, -1, sign("stone_pressure_plate", powered=False))
    b.chest(w - 1, 1, -d + 1, "south", "simple_dungeon"), b.chest(w - 3, 1, -d + 1, "south", "stronghold_corridor")
    b.set(w - 2, 1, -d + 1, "gold_block"), b.lamp(w // 2, 4, -d + 1, hanging=True)
    battlement(b, 0, -d, w, 0, 6, st.stone)
    for x in (3, w):
        b.torch(x, 3, 1, "south")
    b.entry = (1, 5)
    surroundings(b, 2)


@kind("lamp_board")
def lamp_board(b: Build) -> None:
    """A wall of lamps; every lamp has its own lever, so one can draw with light."""
    st = b.style
    pics = b.rng.choice({"small": [("#.#", "...", "###"), ("###", "#.#", "###")], "medium": [(".#.#.", "#####", ".###.", "..#.."), ("#...#", ".....", "#...#", ".###.")],
                         "large": [(".##.##.", "#######", ".#####.", "...#..."), ("##...##", "#.#.#.#", "#..#..#", "#.....#"), ("..###..", ".#...#.", "#.....#", ".#####.")]}[b.size])
    w, h = len(pics[0]), len(pics)
    frame, x1, top = B.full(st.accent), 2 * w - 1, 2 * h + 1
    b.fill(-1, 0, 0, x1, 0, 4, B.full(st.base)), b.fill(-1, 1, 0, x1, top, 0, frame), b.fill(-1, 1, 1, x1, top, 3, "air")
    for i in range(w):                     # lamps stand apart, or each would light its neighbours
        for j in range(h):
            on = pics[h - 1 - j][i] == "#"
            b.set(i * 2, 2 + 2 * j, 0, sign("redstone_lamp", lit=on)), b.set(i * 2, 2 + 2 * j, 1, sign("lever", face="wall", facing="south", powered=on))
    b.fill(-1, top + 1, 0, x1, top + 1, 0, b.slab(st.stone))
    for x in (-1, x1):
        b.fill(x, 1, 0, x, top, 0, b.post())
    if h > 3:                              # steps to reach the upper levers
        for k in (1, 2):
            b.fill(-1, 1, 5 - k, x1, k, 5 - k, B.full(st.floor)), b.fill(-1, k, 5 - k, x1, k, 5 - k, b.stair(st.floor, "north"))
    b.entry = (w - 1, 5)
    surroundings(b, 2, lamps=0)


@kind("trapdoor_pit")
def trapdoor_pit(b: Build) -> None:
    """A hut with a treasure; the plates before it open the floor, so one has to jump."""
    st = b.style
    deep, w = b.pick(4, 7, 12), b.pick(3, 5, 7)
    stone, m = b.aged(st.stone), w // 2
    b.fill(-1, -deep - 1, -1, w + 1, 0, 8, stone), b.fill(0, -deep, 3, w, 0, 4, "air")
    b.fill(0, -deep, 3, w, -deep, 4, "honey_block" if st.hot else "water")
    b.ring(-1, -1, w + 1, 8, 1, 4, stone), b.fill(-1, 5, -1, w + 1, 5, 8, B.full(st.stone)), b.fill(0, 1, 0, w, 4, 7, "air")
    for x in range(0, w + 1):
        b.set(x, 0, 3, "iron_trapdoor[facing=south,half=top,open=false,powered=false]"), b.set(x, 0, 4, "iron_trapdoor[facing=north,half=top,open=false,powered=false]")
        for z in (2, 5):                   # a plate powers the block it lies on, and that the trapdoor beside it
            b.set(x, 0, z, B.full(st.stone)), b.set(x, 1, z, sign("stone_pressure_plate", powered=False))
    for y in range(-deep + 1, 1):          # a way out of the pit
        b.set(w, y, 3, "ladder[facing=south]")
    b.door(m, 1, 8, "north"), b.chest(m, 1, 0, "south", "simple_dungeon"), b.set(m - 1, 1, 0, "gold_block"), b.set(m + 1, 1, 0, "gold_block")
    b.lamp(m, 4, 1, hanging=True), b.lamp(m, 4, 6, hanging=True)
    battlement(b, -1, -1, w + 1, 8, 6, st.stone)
    b.torch(m - 1, 2, 9, "south"), b.torch(m + 1, 2, 9, "south")
    b.entry = (m, 9)
    surroundings(b, 2)


@kind("firework_show")
def firework_show(b: Build) -> None:
    """Dispensers with rockets in a ring; the button in the middle fires them one after another."""
    from .nbt import Byte
    st = b.style
    n = b.pick(4, 6, 9)
    b.fill(-n - 1, 0, -2, n + 1, 0, 3, B.full(st.base)), b.fill(-n - 1, 1, -2, n + 1, 1, 0, B.full(st.stone))
    colours = [11743532, 14602026, 4312372, 6719955, 8073150, 15435844, 15790320, 12801229]
    shapes = ("small_ball", "large_ball", "star", "burst")
    for side in (-1, 1):                   # a line of repeaters goes out from the middle
        for i in range(1, n + 1):
            x = side * i
            if i % 2:
                b.set(x, 2, -1, sign("repeater", facing="west" if side > 0 else "east", delay=4, locked=False, powered=False))
            else:
                b.set(x, 2, -1, "smooth_stone")
                b.set(x, 2, -2, "dispenser[facing=up,triggered=false]"), b.set(x, 2, 0, "dispenser[facing=up,triggered=false]")
                for z in (-2, 0):
                    if b.loot:
                        items = []
                        for k in range(5):
                            stars = [{"shape": b.rng.choice(shapes), "colors": b.rng.sample(colours, 2), "has_trail": Byte(1), "has_twinkle": Byte(k % 2)}]
                            items.append({"Slot": _byte(k), "id": "minecraft:firework_rocket", "count": 16,
                                          "components": {"minecraft:fireworks": {"flight_duration": Byte(1 + k % 3), "explosions": stars}}})
                        b.data[x, 2, z] = {"id": "minecraft:dispenser", "Items": items}
    b.set(0, 2, -1, "smooth_stone"), b.set(0, 2, 0, "smooth_stone")
    b.fill(0, 1, 0, 0, 1, 0, B.full(st.stone))
    button(b, 0, 3, -1), b.set(0, 1, 1, b.stair(st.stone, "north"))
    for x in (-n - 1, n + 1):
        b.fill(x, 2, -1, x, 3, -1, b.fence()), b.lamp(x, 4, -1)
    b.set(0, 2, 0, "air")
    for x in range(-n, n + 1, 3):
        b.set(x, 1, 3, b.stair(st.floor, "south"))
    b.entry = (0, 4)
    surroundings(b, 2)


@kind("melon_machine", ("plains", "forest", "birch_forest", "savanna", "jungle", "cherry", "swamp", "taiga", "desert", "badlands", "dark_forest", "lush_caves", "mangrove", "beach"))
def melon_machine(b: Build) -> None:
    """Pistons that break pumpkins and melons as soon as they grow: observers watch the stems."""
    st = b.style
    n = b.pick(3, 5, 7)
    base = B.full(st.base)
    for r in range(b.pick(1, 1, 2)):
        z = r * 7
        b.fill(-1, 0, z, n + 1, 1, z + 4, base), b.fill(-1, 2, z, n + 1, 5, z + 4, "air"), b.fill(-1, 2, z, n + 1, 4, z, base)
        crop = "melon_stem[age=7]" if (r + n) % 4 == 1 else "pumpkin_stem[age=7]"
        for x in range(0, n + 1):
            b.set(x, 1, z + 1, "farmland[moisture=7]"), b.set(x, 2, z + 1, crop), b.set(x, 3, z + 1, "observer[facing=down,powered=false]")
            b.set(x, 1, z + 2, "dirt"), b.set(x, 3, z + 2, "piston[facing=down,extended=false]")
        wire(b, [(x, 4, zz) for x in range(0, n + 1) for zz in (z + 1, z + 2)])
        for x in (-1, n + 1):
            b.fill(x, 2, z, x, 5, z + 2, base), b.set(x, 1, z + 1, "water"), b.set(x, 0, z + 1, base)
        b.fill(-1, 6, z, n + 1, 6, z + 2, b.slab(st.roof)), b.fill(0, 5, z, n, 5, z, base), b.fill(0, 4, z + 3, n, 5, z + 3, "glass_pane")
        b.fill(-1, 1, z + 4, n + 1, 1, z + 4, b.stair(st.base, "north")), b.chest(n + 1, 2, z + 3, "south", HOME)
    b.entry = None
    surroundings(b, 2)


@kind("egg_machine", ("plains", "forest", "birch_forest", "savanna", "jungle", "cherry", "swamp", "taiga", "desert", "badlands", "dark_forest", "beach", "snowy", "mountains"))
def egg_machine(b: Build) -> None:
    """Hens above hoppers: their eggs roll into chests, and a lever throws them out again."""
    st = b.style
    n = b.pick(3, 5, 9)
    base = B.full(st.base)
    b.fill(-1, 0, -1, n + 1, 0, 4, base), b.fill(-1, 1, -1, n + 1, 1, 4, base), b.fill(-1, 2, 4, n + 1, 5, 4, "air")
    for x in range(0, n + 1):              # the hoppers run to the chest at the end
        b.set(x, 1, 1, "hopper[facing=west,enabled=true]")
        for z in (0, 2):
            b.set(x, 1, z, "hopper[facing=%s,enabled=true]" % ("south" if z == 0 else "north"))
    b.set(-1, 1, 1, "hopper[facing=south,enabled=true]"), b.chest(-1, 1, 2, "west", HOME) if b.loot else b.set(-1, 1, 2, "chest[facing=west]")
    b.set(-1, 2, 2, "air")
    b.ring(-1, -1, n + 1, 3, 2, 4, "glass"), b.fill(0, 2, 0, n, 4, 2, "air")
    b.set(-1, 2, 2, "glass")
    for x in (-1, n + 1):
        for z in (-1, 3):
            b.fill(x, 1, z, x, 4, z, b.post())
    b.fill(-1, 5, -1, n + 1, 5, 3, b.slab(st.roof))
    b.set(n // 2, 2, 3, State(st.floor + "_fence_gate", (("facing", "south"),))), b.set(n // 2, 3, 3, "air"), b.set(n // 2, 1, 4, b.stair(st.base, "north"))
    for i in range(b.pick(4, 7, 12)):
        b.entity(i % (n + 1), 2, i % 3, "chicken", b.rng.randrange(360))
    b.fill(-2, 1, 1, -2, 1, 3, "air"), b.fill(-2, 0, 1, -2, 0, 3, base)
    x = n + 1                              # a dispenser throws eggs for new hens
    b.set(x, 2, 1, "dispenser[facing=west,triggered=false]")
    if b.loot:
        b.data[x, 2, 1] = {"id": "minecraft:dispenser", "Items": [{"Slot": _byte(0), "id": "minecraft:egg", "count": 16}]}
    b.set(x + 1, 1, 1, base), b.set(x + 1, 0, 1, base), b.set(x + 1, 2, 1, base), b.set(x + 1, 2, 2, "air"), button(b, x + 2, 2, 1, "east"), b.set(x + 1, 3, 1, b.slab(st.base))
    b.entry = (n // 2, 5)
    surroundings(b, 2)
