"""Pieces that the castles, dwellings and shrines of the realms share."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .parts import Room, battlement, cone, furnish
from .shapes import turret


def tower(b: Build, cx, cz, r, high, wall, floor, roof: str = "", trim: str = "", rise: float = 1.7, things=(), glass: str = "", door: str = "south", step: int = 5) -> list[Room]:
    """A round tower with a door, a ladder and furnished floors; a pointed ``roof``, or merlons without one."""
    rooms = turret(b, cx, cz, r, 0, high, wall, floor, step, glass)
    b.disc(cx, cz, r, high, high, floor), b.disc(cx, cz, r, high, high, wall, inner=r - .9)
    if roof:
        cone(b, cx, cz, r, high + 1, roof, trim or roof, rise)
    else:
        merlons(b, cx, cz, r, high + 1, wall)
        for y in range(rooms[-1].y - 1, high + 1):
            b.set(cx, y, cz - r + 1, "ladder[facing=south]")
        rooms[-1].keep(cx, cz - r + 1), rooms[-1].keep(cx, cz - r + 2)
    if door == "south":
        b.set(cx, 3, cz + r, b.mix(wall)), b.door(cx, 1, cz + r)
        for z in range(cz, cz + r):
            rooms[0].keep(cx, z)
    each = max(1, math.ceil(len(things) / len(rooms)))
    for i, room in enumerate(rooms):
        furnish(room, ["lamp", *things[i * each:(i + 1) * each]])
    return rooms


def merlons(b: Build, cx, cz, r, y, wall) -> None:
    for x in range(-r - 1, r + 2):
        for z in range(-r - 1, r + 2):
            if r - .9 < math.hypot(x, z) <= r + .3:
                b.set(cx + x, y, cz + z, b.mix(wall))
                if (x + z) % 2 == 0:
                    b.set(cx + x, y + 1, cz + z, b.mix(wall))


def keep_(b: Build, x0, z0, x1, z1, y0, high, wall, floor, crown: bool = True) -> Room:
    """A square block of a castle with a flat top and merlons."""
    b.fill(x0, y0, z0, x1, y0, z1, floor), b.fill(x0, y0 + 1, z0, x1, high, z1, "air")
    b.ring(x0, z0, x1, z1, y0, high, wall), b.fill(x0, high, z0, x1, high, z1, floor), b.ring(x0, z0, x1, z1, high, high, wall)
    if crown:
        battlement(b, x0, z0, x1, z1, high + 1, wall)
    return Room(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y0 + 1, high - y0 - 1)


def arch(b: Build, x0, x1, y1, z0, z1) -> None:
    """A way through a wall with a rounded top."""
    b.fill(x0, 1, min(z0, z1), x1, y1, max(z0, z1), "air")
    for z in range(min(z0, z1), max(z0, z1) + 1):
        if x1 - x0 > 1:
            stuff = b.style.stone if b.style.stone in B.WITH_STAIRS else "stone_bricks" if not b.style.hot else "polished_blackstone_bricks"
            b.set(x0, y1, z, b.stair(stuff, "west", "top")), b.set(x1, y1, z, b.stair(stuff, "east", "top"))


def slits(b: Build, x0, z0, x1, z1, y, glass: str = "", gap: int = 3) -> None:
    """Narrow windows, two high, in four walls."""
    glass = glass or b.style.glass
    for x in range(x0 + 2, x1 - 1, gap):
        for z in (z0, z1):
            if B.is_full(b.get(x, y, z).name) and B.is_full(b.get(x, y + 1, z).name):
                b.fill(x, y, z, x, y + 1, z, glass)
    for z in range(z0 + 2, z1 - 1, gap):
        for x in (x0, x1):
            if B.is_full(b.get(x, y, z).name) and B.is_full(b.get(x, y + 1, z).name):
                b.fill(x, y, z, x, y + 1, z, glass)


def flag(b: Build, x, y, z, high: int, dye: str = "", wide: int = 3, tall: int = 2) -> None:
    """A pole with a flag of wool."""
    b.fill(x, y, z, x, y + high, z, b.fence())
    for i in range(1, wide + 1):
        b.fill(x + i, y + high - tall + 1, z, x + i, y + high, z, (dye or b.style.dye) + "_wool")


def climb(b: Build, x, z, y0, y1, way: str = "south") -> None:
    """A ladder that leans on the block behind it."""
    dx, _, dz = B.SIDES[way]
    for y in range(y0, y1 + 1):
        b.set(x, y, z, f"ladder[facing={way}]")
        if not B.is_full(b.get(x - dx, y, z - dz).name):
            b.set(x - dx, y, z - dz, B.full(b.style.floor))


def yard(b: Build, r: float, stuff, inner: float = -1) -> None:
    b.disc(0, 0, r, 0, 0, stuff, inner=inner)


def hall(b: Build, room: Room, x: int, z: int) -> None:
    """Keeps the way in from ``x``, ``z`` free."""
    for d in range(3):
        room.keep(x, z - d)
