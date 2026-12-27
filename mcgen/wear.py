"""What time does to a building: moss and vines, or a ruin."""

from __future__ import annotations

import itertools
import math
from collections import deque

from . import blocks as B
from .blocks import AIR, FACES, OPPOSITE, SIDES, State
from .build import Build

_MOSSY = {"cobblestone": "mossy_cobblestone", "stone_brick": "mossy_stone_brick", "stone_bricks": "mossy_stone_bricks"}
_CRACKED = {"stone_bricks": "cracked_stone_bricks", "deepslate_bricks": "cracked_deepslate_bricks",
            "deepslate_tiles": "cracked_deepslate_tiles", "nether_bricks": "cracked_nether_bricks",
            "polished_blackstone_bricks": "cracked_polished_blackstone_bricks"}
_STAY = ("spawner", "chest", "barrel", "scaffolding")
# What grows in the place of blocks, by the biome.
_SPREAD = {"mossy": "moss_block", "pale": "pale_moss_block", "sculk": "sculk", "crimson": "nether_wart_block",
           "warped": "warped_wart_block", "soul": "soul_soil", "nether": "netherrack", "lava": "magma_block",
           "ice": "packed_ice", "snow": "snow_block", "end": "end_stone", "sand": None}


def _outside(b: Build) -> set[tuple]:
    """Empty cells reached from around the building."""
    x0, y0, z0, x1, y1, z1 = b.bounds()
    start = (x0 - 1, y1 + 1, z0 - 1)
    seen, queue = {start}, deque([start])
    while queue:
        x, y, z = queue.popleft()
        for dx, dy, dz in FACES.values():
            p = (x + dx, y + dy, z + dz)
            if p in seen or not (x0 - 1 <= p[0] <= x1 + 1 and max(0, y0 - 1) <= p[1] <= y1 + 1
                                 and z0 - 1 <= p[2] <= z1 + 1):
                continue
            near = b.cells.get(p, AIR).name
            if near == "air" or near in B.PLANTS:
                seen.add(p)
                queue.append(p)
    return seen


def _patches(b: Build, size: float = 3.5):
    """A smooth random field between 0 and 1."""
    waves = [(b.rng.uniform(-1, 1) / size, b.rng.uniform(-1, 1) / size, b.rng.uniform(-1, 1) / size,
              b.rng.uniform(0, 6.3)) for _ in range(7)]
    return lambda x, y, z: .5 + sum(math.sin(2 * (x * a + y * c + z * d) + p) for a, c, d, p in waves) / 7


def _in_reach(b: Build, p: tuple) -> bool:
    x0, y0, z0, x1, y1, z1 = b.box
    return x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1


def overgrow(b: Build, much: float = 1.0) -> None:
    b.box = b.bounds()
    field, outside = _patches(b), _outside(b)
    kinds = b.style.old
    spread = _SPREAD.get(kinds[1])
    for p, s in list(b.cells.items()):
        if s == AIR or p in b.fixed or p in b.data:
            continue
        name = s.name
        if spread == "moss_block":
            for old, new in _MOSSY.items():
                if name == old or name.startswith(old + "_") and name[len(old):] in ("_stairs", "_slab", "_wall"):
                    if field(*p) > .45:
                        b.cells[p] = State(name.replace(old, new, 1), s.props)
        faces = [w for w, (dx, dy, dz) in FACES.items() if (p[0] + dx, p[1] + dy, p[2] + dz) in outside]
        if not faces or not B.is_full(name) or name.endswith("_leaves") or name in B.FALLING or "glass" in name:
            continue
        thick = field(p[0] + 40, p[1], p[2])
        if spread and p[1] > 0 and thick > .74 - .04 * much and b.chance(.6) and name not in _STAY and \
                not name.endswith(("_log", "_stem")):
            b.cells[p] = State(spread)
        for way in faces:
            dx, dy, dz = FACES[way]
            q = (p[0] + dx, p[1] + dy, p[2] + dz)
            if not _in_reach(b, q) or b.cells.get(q, AIR) != AIR:
                continue
            if way == "up":
                top = {"mossy": "moss_carpet", "pale": "pale_moss_carpet[bottom=true]",
                       "snow": "snow[layers=%d]" % b.rng.randint(1, 4), "ice": "snow[layers=2]"}.get(kinds[1])
                if top and p[1] > 0 and field(*p) > .55 and b.chance(.5):
                    b.set(*q, top)
                elif kinds[1] == "sand" and p[1] <= 0 and thick > .5 and b.chance(.35):
                    b.set(*q, b.style.ground)
            elif way in SIDES and kinds[0] == "vine" and p[1] >= 0 and field(*p) > .52 and b.chance(.55):
                for down in range(b.rng.randint(1, 4)):
                    at = (q[0], q[1] - down, q[2])
                    if at not in outside or b.cells.get(at, AIR) != AIR or at[1] < 1:
                        break
                    b.set(*at, State("vine", ((OPPOSITE[way], "true"),)))
            elif way == "down" and p[1] > 3 and b.chance(.12 * much):
                hang = {"crimson": "weeping_vines", "nether": "weeping_vines", "pale": "pale_hanging_moss[tip=true]",
                        "mossy": "hanging_roots"}.get(kinds[1])
                if hang:
                    b.set(*q, hang)


def ruin(b: Build) -> None:
    """A ruin still shows what it was: what falls to pieces at once is broken more gently."""
    def standing() -> int:
        return sum(s != AIR and p[1] > 1 for p, s in b.cells.items())
    whole, cells, data, things = standing(), dict(b.cells), dict(b.data), list(b.entities)
    for mercy in (0, .15, .3, .45, .6):
        b.cells, b.data, b.entities = dict(cells), dict(data), list(things)
        _break(b, mercy)
        if standing() >= whole * .5 and all(b.cells.get(p, AIR) != AIR for p in b.fixed):
            break
    overgrow(b, 1.6)


def _break(b: Build, mercy: float) -> None:
    """Makes holes from the top down; what loses its hold falls."""
    b.box = b.bounds()
    x0, y0, z0, x1, y1, z1 = b.box
    loose_before, adrift_before = _loose(b), _loose(b, AROUND)
    field = _patches(b, 5)
    high = max(1, y1)
    cx, cz = b.rng.choice(((x0, z0), (x1, z0), (x0, z1), (x1, z1), (x1, (z0 + z1) / 2)))
    wide = math.hypot(x1 - x0, z1 - z0)
    gone = []
    for p, s in list(b.cells.items()):
        x, y, z = p
        if s == AIR or y < 1 or p in b.fixed or s.name in _STAY:
            continue
        if any(b.get(x + dx, y + dy, z + dz).name in ("water", "lava") for way, (dx, dy, dz) in FACES.items() if way != "down"):
            continue                       # or the pools would run out
        near = 1 - math.hypot(x - cx, z - cz) / wide
        risk = .75 * (y / high) + .6 * near + .55 * (field(*p) - .5) - .62 - mercy
        fragile = "glass" in s.name or s.name.endswith(("_door", "_trapdoor", "_carpet"))
        if risk > 0 and b.rng.random() < min(1, risk * 5) or fragile and b.chance(.45 * (1 - mercy * 1.6)) or b.chance(.03 * (1 - mercy * 1.6)):
            gone.append(p)
        elif s.name in _CRACKED and b.chance(.4):
            b.cells[p] = State(_CRACKED[s.name])
    names = [b.cells[p].name for p in gone if B.is_full(b.cells[p].name) and "leaves" not in b.cells[p].name]
    for p in gone:
        b.set(*p, "air")
    # What only leans on corners, as roofs and sails do, may stay as long as it leans.
    while True:
        adrift = _loose(b, AROUND) - adrift_before
        fallen = {p for p in _loose(b) - loose_before if p not in b.fixed and b.cells[p].name not in _STAY} | \
            {p for p in adrift if b.cells[p].name != "spawner"}
        if not fallen:
            break
        for p in fallen:
            b.set(*p, "air")
    for _ in range(min(len(names) // 6, 40)):              # rubble
        x, z = b.rng.randint(x0, x1), b.rng.randint(z0, z1)
        for y in range(high, 0, -1):
            if b.empty(x, y, z) and B.sturdy(b.get(x, y - 1, z), "up"):
                b.set(x, y, z, State(b.rng.choice(names)))
                break
    for p, s in list(b.cells.items()):                     # webs under what is left
        x, y, z = p
        if s == AIR and y > 1 and B.is_full(b.get(x, y + 1, z).name) and b.chance(.04) and \
                any(B.is_full(b.get(x + dx, y, z + dz).name) for dx, _, dz in SIDES.values()):
            b.set(x, y, z, "cobweb")


AROUND = [d for d in itertools.product((-1, 0, 1), repeat=3) if d != (0, 0, 0)]


def crumbs(b: Build) -> None:
    """A few blocks that hang in the air by themselves go away."""
    b.box = b.bounds()
    left = _loose(b, AROUND)
    if len(left) < 6:
        for p in left:
            b.drop(*p)


def _loose(b: Build, ways=tuple(FACES.values())) -> set[tuple]:
    """Blocks with no way down to the ground through other blocks."""
    solid = {p for p, s in b.cells.items() if s != AIR}
    seen = {p for p in solid if p[1] <= 0}
    queue = deque(seen)
    while queue:
        x, y, z = queue.popleft()
        for dx, dy, dz in ways:
            p = (x + dx, y + dy, z + dz)
            if p in solid and p not in seen:
                seen.add(p)
                queue.append(p)
    return solid - seen


def snowfall(b: Build) -> None:
    """Snow on whatever is flat and open to the sky."""
    tops: dict[tuple, int] = {}
    for (x, y, z), s in b.cells.items():
        if s != AIR and y > tops.get((x, z), -99):
            tops[x, z] = y
    ceiling = b.bounds()[4]
    for (x, z), y in tops.items():
        s = b.get(x, y, z)
        if y < ceiling and y > 0 and (B.sturdy(s, "up") or s.name.endswith("_leaves")) and \
                s.name not in ("packed_ice", "ice", "blue_ice", "spawner") and b.chance(.85):
            b.set(x, y + 1, z, "snow[layers=%d]" % b.rng.choice((1, 1, 2)))
