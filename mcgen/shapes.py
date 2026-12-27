"""Simple solids and pieces of land that the newer kinds are made of."""

from __future__ import annotations

import math
from dataclasses import replace

from . import blocks as B
from .blocks import State
from .build import Build
from .parts import Room, plant


def dress(b: Build, **changes) -> None:
    """Other materials than those of the biome."""
    b.style = replace(b.style, **changes)


def shell(b: Build, x0, y0, z0, x1, y1, z1, wall, floor=None, roof=None) -> Room:
    """A room with walls, a floor at ``y0`` and a ceiling at ``y1``."""
    b.fill(x0, y0 + 1, z0, x1, y1 - 1, z1, "air")
    b.ring(x0, z0, x1, z1, y0, y1, wall)
    b.fill(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1, floor or wall)
    b.fill(x0 + 1, y1, z0 + 1, x1 - 1, y1, z1 - 1, roof or wall)
    return Room(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, y0 + 1, y1 - y0 - 1)


def blob(b: Build, cx, cy, cz, rx, ry, rz, block, keep: bool = False, hollow: float = 0, inside="air") -> None:
    """An ellipsoid; ``hollow`` is how thick its shell is."""
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                d = math.sqrt(((x - cx) / (rx + .3)) ** 2 + ((y - cy) / (ry + .3)) ** 2 + ((z - cz) / (rz + .3)) ** 2)
                if d <= 1:
                    deep = (1 - d) * min(rx, ry, rz)
                    if hollow and deep >= hollow:
                        if inside is not None:
                            b.set(x, y, z, inside, keep)
                    else:
                        b.set(x, y, z, b.mix(block), keep)


def line(b: Build, p, q, block, r: float = 0, keep: bool = False) -> None:
    """A bar from one point to another."""
    n = max(1, math.ceil(max(abs(q[i] - p[i]) for i in range(3)) * (2 if r else 1)))
    for i in range(n + 1):
        x, y, z = (p[k] + (q[k] - p[k]) * i / n for k in range(3))
        if r:
            blob(b, x, y, z, r, r, r, block, keep)
        else:
            b.set(round(x), round(y), round(z), b.mix(block), keep)


def turret(b: Build, cx, cz, r, y0, y1, wall, floor, step: int = 5, glass: str = "") -> list[Room]:
    """A round tower with a floor every ``step`` levels and a ladder by its north wall."""
    b.disc(cx, cz, r, y0, y0, wall)
    b.disc(cx, cz, r, y0 + 1, y1, "air"), b.disc(cx, cz, r, y0 + 1, y1, wall, inner=r - .9)
    rooms, k = [], max(1, int((r - 1) * .72))
    levels = list(range(y0, y1 - 2, step))
    for y in levels:
        b.disc(cx, cz, r - 1, y, y, floor)
        room = Room(b, cx - k, cz - k, cx + k, cz + k, y + 1, step - 1)
        for z in range(cz - r + 1, cz + 1 if y == y0 else cz - r + 3):
            room.keep(cx, z)
        rooms.append(room)
        for x, z in ((cx - r, cz), (cx + r, cz), *(((cx, cz + r),) if y > y0 else ())):
            b.set(x, y + 2, z, glass or b.style.glass), b.set(x, y + 3, z, glass or b.style.glass)
    for y in range(y0 + 1, levels[-1] + 1):
        b.set(cx, y, cz - r + 1, "ladder[facing=south]"), b.set(cx, y, cz - r, b.mix(wall))
    return rooms


def column(b: Build, x, z, y0, y1, stone: str, shaft: str = "") -> None:
    """A pillar with a base and a head."""
    b.fill(x, y0, z, x, y1, z, shaft or B.full(stone))
    for y, half in ((y0, "bottom"), (y1, "top")):
        for way, (dx, _, dz) in B.SIDES.items():
            b.set(x + dx, y, z + dz, b.stair(stone, B.OPPOSITE[way], half), keep=True)


def rim(b: Build, x0, z0, x1, z1, y, material: str, half: str = "bottom", inward: bool = True, keep=False) -> None:
    """Stairs all around, going up to the middle."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                way = "south" if z == z0 else "north" if z == z1 else "east" if x == x0 else "west"
                b.set(x, y, z, b.stair(material, way if inward else B.OPPOSITE[way], half), keep)


def flight(b: Build, x0, x1, y0, y1, z, material: str, way: str = "north") -> None:
    """Broad stairs from level ``y0`` at ``z`` up to ``y1``, going ``way`` (north or south)."""
    step = -1 if way == "north" else 1
    for i, y in enumerate(range(y0, y1 + 1)):
        for x in range(x0, x1 + 1):
            b.set(x, y, z + step * i, b.stair(material, way))
            b.fill(x, min(0, y0), z + step * i, x, y - 1, z + step * i, B.full(material)) if y > min(0, y0) else None
            b.fill(x, y + 1, z + step * i, x, y + 3, z + step * i, "air")


# ---------------------------------------------------------------------------
# land
# ---------------------------------------------------------------------------
_ROCK = {"wooded_badlands": (("terracotta", 3), ("orange_terracotta", 2), ("brown_terracotta", 1)),
         "sulfur_caves": (("sulfur", 4), ("cinnabar", 2)), "ice_caves": (("packed_ice", 4), ("snow_block", 2), ("calcite", 1)), "frozen_ocean": (("packed_ice", 3), ("stone", 2)),
         "ice_spikes": (("packed_ice", 3), ("snow_block", 1)), "old_growth_taiga": (("mossy_cobblestone", 3), ("stone", 2), ("cobblestone", 1)),
         "desert": (("sandstone", 5), ("smooth_sandstone", 2)), "beach": (("stone", 3), ("andesite", 2), ("gravel", .3)),
         "badlands": (("terracotta", 3), ("orange_terracotta", 3), ("red_sandstone", 1)),
         "savanna": (("stone", 3), ("granite", 3), ("coarse_dirt", 1)),
         "snowy": (("stone", 4), ("packed_ice", 1), ("andesite", 1)), "end": (("end_stone", 1),),
         "deep_dark": (("deepslate", 4), ("cobbled_deepslate", 2), ("sculk", 1)),
         "dripstone": (("dripstone_block", 4), ("stone", 1), ("granite", 1)),
         "nether_wastes": (("netherrack", 5), ("blackstone", 1)), "crimson_forest": (("netherrack", 5), ("nether_wart_block", 1)),
         "warped_forest": (("netherrack", 4), ("warped_wart_block", 1)), "soul_valley": (("soul_soil", 3), ("bone_block", .4), ("basalt", 1)),
         "basalt": (("basalt", 3), ("blackstone", 3), ("magma_block", .3)), "ocean": (("stone", 3), ("prismarine", 1), ("andesite", 1)),
         "mushroom": (("stone", 4), ("diorite", 1)), "pale_garden": (("stone", 3), ("tuff", 2), ("pale_moss_block", 1)),
         "cherry": (("stone", 4), ("calcite", 1), ("diorite", 1))}


def rock(b: Build) -> list:
    """What rocks are of in this biome."""
    return list(_ROCK.get(b.style.key) or _ROCK.get(b.style.family, (("stone", 5), ("andesite", 2), ("cobblestone", 1), ("mossy_cobblestone", 1))))


def waves(b: Build, size: float = 6):
    """Smooth hills between 0 and 1 over ``x`` and ``z``."""
    parts = [(b.rng.uniform(-1, 1) / size * 2, b.rng.uniform(-1, 1) / size * 2, b.rng.uniform(0, 6.3)) for _ in range(6)]
    return lambda x, z: .5 + sum(math.sin(x * a + z * c + p) for a, c, p in parts) / 12


def land(b: Build, r: int, height, rocky: int = 99, plants: float = .16, r2: int = 0) -> dict:
    """Ground whose level at every place is ``height(x, z, far)``, ``far`` being 0 in the middle and 1 at the edge.

    Above ``rocky`` it is bare rock.  Tells the level of every place.
    """
    st, rng, stone, level = b.style, b.rng, rock(b), {}
    turn = [(rng.uniform(0, 6.3), rng.randint(2, 6)) for _ in range(3)]
    r2 = r2 or r
    for x in range(-r, r + 1):
        for z in range(-r2, r2 + 1):
            a = math.atan2(z, x)
            far = math.hypot(x / (r + .5), z / (r2 + .5)) * (1.07 + .025 * sum(math.sin(a * n + p) for p, n in turn))
            if far > 1:
                continue
            h = height(x, z, far)
            if h is None:
                continue
            level[x, z] = h = max(0, round(h))
            for y in range(0, h + 1):
                deep = h - y
                b.set(x, y, z, b.mix(stone) if h > rocky or deep > 2 else st.ground if deep == 0 else st.under)
    for (x, z), h in level.items():
        # sand that hangs over a slope would slide down
        if st.plants and h <= rocky and rng.random() < plants:
            plant(b, x, h + 1, z, rng.choice(st.plants))
    return level


def pool(b: Build, cells, y: int, liquid: str, bed) -> None:
    """Still water or lava in the ground, with a bed below and banks around."""
    cells = set(cells)
    for x, z in cells:
        b.set(x, y, z, liquid)
        b.set(x, y - 1, z, b.mix(bed))
        for up in (1, 2):
            b.set(x, y + up, z, "air")
        for dx, _, dz in B.SIDES.values():
            if (x + dx, z + dz) not in cells and b.get(x + dx, y, z + dz).name in {"air", "farmland"} | B.PLANTS:
                b.set(x + dx, y, z + dz, b.mix(bed))


def round_cells(r: float, wobble: float = 0, b: Build | None = None, cx: int = 0, cz: int = 0) -> list:
    p = [b.rng.uniform(0, 6.3) for _ in range(2)] if b else (0, 0)
    n = math.ceil(r + wobble) + 1
    return [(cx + x, cz + z) for x in range(-n, n + 1) for z in range(-n, n + 1) if math.hypot(x, z) <= r + .3 + wobble * (
        math.sin(2 * math.atan2(z, x) + p[0]) + .6 * math.sin(3 * math.atan2(z, x) + p[1]))]


def liquid(b: Build) -> str:
    return "lava" if b.style.hot else "water"


def concrete(dye: str) -> str:
    return dye + "_concrete"


def sign(name: str, **props) -> State:
    return State(name, tuple(sorted((k, str(v).lower()) for k, v in props.items())))
