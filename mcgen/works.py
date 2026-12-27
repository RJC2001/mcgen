"""Redstone that is part of a building: doors, lamps, bells, gates and bridges that move."""

from __future__ import annotations

from . import blocks as B
from .blocks import OPPOSITE, SIDES, State
from .build import Build
from .shapes import sign

DARK = ("lush_caves", "dripstone", "deep_dark", "sulfur_caves", "ice_caves", "end")            # no day and night there
FOOD = ("bread", "cooked_beef", "pumpkin_pie", "honey_bottle", "cookie", "baked_potato", "apple", "mushroom_stew")
TRAPS = {"necropolis", "inferno", "orcs", "pirate", "gothic", "wasteland", "ancient", "marsh"}


def wire(b: Build, cells) -> None:
    """Redstone dust along the cells, each joined to its neighbours."""
    cells = set(cells)
    for x, y, z in cells:
        met = {}
        for way, (dx, _, dz) in SIDES.items():
            near = b.get(x + dx, y, z + dz)
            met[way] = "side" if (x + dx, y, z + dz) in cells or (x + dx, y - 1, z + dz) in cells or \
                near.name in ("observer", "repeater") and near.get("facing") in (way, OPPOSITE[way]) else \
                "up" if (x + dx, y + 1, z + dz) in cells else "none"
        ways = [w for w, v in met.items() if v != "none"]
        if len(ways) == 1:                 # a line goes straight on
            met[OPPOSITE[ways[0]]] = "side"
        elif not ways:
            met = dict.fromkeys(met, "side")
        b.set(x, y, z, sign("redstone_wire", power=0, **met))


def lever(b: Build, x, y, z, facing: str = "south") -> None:
    b.set(x, y, z, sign("lever", face="wall", facing=facing, powered=False))


def button(b: Build, x, y, z, facing: str = "", kind: str = "stone") -> None:
    """On a wall that looks ``facing``, or on a floor."""
    b.set(x, y, z, sign(kind + "_button", face="wall" if facing else "floor", facing=facing or "south", powered=False))


# ---------------------------------------------------------------------------
# things that move
# ---------------------------------------------------------------------------
def sliding_gate(b: Build, x: int, z: int, wall, panel, y: int = 1) -> None:
    """A way through a wall, two wide and two high, that a lever on either side shuts and opens.

    It takes ten blocks from ``x`` - 4, three from ``z`` - 1 and five up from ``y``.
    """
    b.fill(x - 4, y, z - 1, x + 5, y + 4, z + 1, wall)
    b.fill(x, y, z - 1, x + 1, y + 1, z + 1, "air")
    for side, way, s in ((x - 1, "east", -1), (x + 2, "west", 1)):
        for h in (y, y + 1):
            b.set(side, h, z, b.mix(panel))
            b.set(side + s, h, z, sign("sticky_piston", facing=way, extended=False))
        b.set(side + 2 * s, y + 3, z, "air")
        for d, facing in ((2, "south"), (-2, "north")):
            lever(b, side + 2 * s, y + 2, z + d, facing)
    wire(b, [(x - 3, y + 2, z), *((i, y + 3, z) for i in range(x - 2, x + 4)), (x + 4, y + 2, z)])
    for i in range(x - 4, x + 6):              # what carries and powers the dust must be whole blocks
        for h in range(y, y + 3):
            if not B.is_full(b.get(i, h, z).name) and b.get(i, h, z).name not in ("sticky_piston", "redstone_wire", "air"):
                b.set(i, h, z, "stone")


def sliding_bridge(b: Build, z: int, y: int, floor, beam, rail) -> None:
    """A walk of three blocks around ``x`` 0 with a gap at ``z`` and ``z`` + 1 that a lever closes.

    ``y`` is the level one walks on.  It takes ``x`` -3 to 3 and ``z`` - 4 to ``z`` + 5, and two levels below ``y``.
    """
    for z0, z1 in ((z - 5, z - 1), (z + 2, z + 6)):
        b.fill(-3, y - 2, z0, 3, y, z1, beam), b.fill(-2, y, z0, 2, y, z1, floor)
    for s in (-3, 3):
        b.fill(s, y - 2, z, s, y, z + 1, beam)
        for i in range(z - 5, z + 7):
            b.set(s, y + 1, i, rail)
    b.fill(-2, y - 2, z, 2, y, z + 1, "air")
    lines = [(3, y - 1, i) for i in range(z - 4, z + 6)]
    for far, way, s in ((z - 2, "south", -1), (z + 3, "north", 1)):
        for x in (-1, 0, 1):
            b.set(x, y, far, sign("sticky_piston", facing=way, extended=False)), b.set(x, y - 1, far, "stone")
            b.set(x, y - 1, far + s, sign("repeater", facing=OPPOSITE[way], delay=1, locked=False, powered=False))
            b.set(x, y - 2, far + s, "stone")
        lines += [(x, y - 1, far + 2 * s) for x in range(-1, 3)]
    for p in lines:
        b.set(p[0], p[1] - 1, p[2], "stone")
    b.set(3, y, z, "stone")
    wire(b, lines)
    lever(b, 2, y, z, "west")


def strong_door(b: Build, x, y, z, wall) -> None:
    """An iron door in a wall along ``x`` that opens to a button on either side."""
    for half, dy in (("lower", 0), ("upper", 1)):
        b.set(x, y + dy, z, State("iron_door", (("facing", "north"), ("half", half), ("hinge", "left"), ("open", "false"))))
    b.fill(x + 1, y, z, x + 1, y + 1, z, wall)
    button(b, x + 1, y + 1, z + 1, "south"), button(b, x + 1, y + 1, z - 1, "north")


def dispenser(b: Build, x, y, z, facing: str, items, block: str = "dispenser") -> None:
    b.set(x, y, z, sign(block, facing=facing, triggered=False))
    if b.loot:
        b.data[x, y, z] = {"id": "minecraft:" + block, "Items": [
            {"Slot": _byte(i), "id": "minecraft:" + item, "count": n} for i, (item, n) in enumerate(items)]}


def _byte(n: int):
    from .nbt import Byte
    return Byte(n)


# ---------------------------------------------------------------------------
# what any building gets
# ---------------------------------------------------------------------------
def _doors(b: Build) -> int:
    """Pressure plates open the doors by themselves."""
    many = 0
    for (x, y, z), s in list(b.cells.items()):
        if not s.name.endswith("_door") or s.name == "iron_door" or s.get("half") != "lower":
            continue
        dx, _, dz = SIDES[s.get("facing")]
        plate = "stone_pressure_plate" if s.name.startswith(("crimson", "warped")) else s.name[:-5] + "_pressure_plate"
        for q in (-1, 1):
            p = (x + q * dx, y, z + q * dz)
            if (b.get(*p).name == "air" or b.get(*p).name in B.PLANTS) and B.is_full(b.get(p[0], y - 1, p[2]).name):
                b.set(*p, sign(plate, powered=False))
                many += 1
    return many


def _porch(b: Build) -> int:
    """A lamp with its lever by the front door."""
    for (x, y, z), s in sorted(b.cells.items(), key=lambda c: (-c[0][2], c[0])):
        if s.name.endswith("_door") and s.get("half") == "upper" and s.get("facing") == "north":
            for side in (2, -2, 1, -1):
                spot = b.get(x + side, y, z)
                if B.is_full(spot.name) and "glass" not in spot.name and (x + side, y, z) not in b.data and b.empty(x + side, y, z + 1) and b.empty(x + side, y + 1, z + 1) \
                        and b.get(x + side, y + 1, z).name != "air":
                    b.set(x + side, y, z, "redstone_lamp[lit=false]")
                    lever(b, x + side, y, z + 1)
                    return 1
    return 0


def _night_lamps(b: Build) -> int:
    """Lamps outside that go on at dusk."""
    if b.style.hot or b.style.key in DARK or b.style.family in DARK:
        return 0
    top, many = {}, 0
    for x, y, z in (p for p, s in b.cells.items() if s != B.AIR):
        top[x, z] = max(y, top.get((x, z), y))
    for (x, y, z), s in list(b.cells.items()):
        if s.name in ("lantern", "soul_lantern") and s.get("hanging") == "false" and top[x, z] == y and y < 6 and \
                b.get(x, y - 1, z).name.endswith(("_fence", "_wall")) and b.chance(.7):
            b.set(x, y, z, "redstone_lamp[lit=false]"), b.set(x, y + 1, z, "daylight_detector[inverted=true,power=0]")
            many += 1
    return many


def _trap(b: Build) -> int:
    """A chest that shoots at whoever opens it: it powers the block below, and that the dispenser before it."""
    chests = [(p, s) for p, s in sorted(b.cells.items()) if s.name == "chest" and p in b.data]
    b.rng.shuffle(chests)
    for (x, y, z), s in chests:
        dx, _, dz = SIDES[s.get("facing", "south")]
        front, below = b.get(x + dx, y - 1, z + dz), b.get(x, y - 1, z)
        if b.empty(x + dx, y, z + dz) and B.is_full(front.name) and B.is_full(below.name) and "glass" not in below.name and y - 1 > b.bounds()[1]:
            b.cells[x, y, z] = State("trapped_chest", s.props)
            b.data[x, y, z] = {**b.data[x, y, z], "id": "minecraft:trapped_chest"}
            dispenser(b, x + dx, y - 1, z + dz, "up", [("arrow", 12)])
            return 1
    return 0


def equip(b: Build, group: str) -> None:
    """Gives a finished building its redstone."""
    _doors(b)
    _porch(b)
    _night_lamps(b)
    if group in TRAPS and b.chance(.6):
        _trap(b)
