"""The wood of the elves: white towers, houses in the crowns and beings of bark and light."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .kit import climb, hall, tower
from .parts import Room, cone, furnish, plant, surroundings
from .places import GREEN
from .shapes import blob, line, pool, round_cells

WOOD = (*GREEN, "lush_caves", "mushroom")
STORE, BOOKS = "village/village_temple", "stronghold_library"
BLUE = ("blue_orchid", "cornflower", "lily_of_the_valley", "azure_bluet", "allium")


def bark(b: Build, axis: str = "y"):
    wood = b.style.tree[0] if b.style.tree[0] in B.WOODS else "birch"
    return b.post(axis, wood)


def leaf(b: Build) -> str:
    wood = b.style.tree[1] if b.style.tree[1] in B.WOODS else "birch"
    return B.leaves(wood)


def crown(b: Build, cx, cy, cz, r, ry: float = 0) -> None:
    """A round mass of leaves with lights in it."""
    blob(b, cx, cy, cz, r, ry or r * .7, r, [(leaf(b), 12), ("flowering_azalea_leaves", 2), ("shroomlight", .25)], keep=True)


def flowers(b: Build, r: int, share: float = .25) -> None:
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if b.empty(x, 1, z) and b.get(x, 0, z).name in ("grass_block", "moss_block") and b.chance(share):
                plant(b, x, 1, z, b.rng.choice(BLUE))


def great_trunk(b: Build, r: float, high: int) -> None:
    """A trunk that is wider at its roots."""
    for y in range(0, high + 1):
        b.disc(0, 0, r + (1.2 if y < 1 else .5 if y < 3 else 0), y, y, bark(b))
    for a in range(5):
        x, z = math.cos(a * 1.257 + .3), math.sin(a * 1.257 + .3)
        line(b, (x * r, 2, z * r), (x * (r + 3), 0, z * (r + 3)), bark(b))


@kind("elf_house", WOOD)
def elf_house(b: Build) -> None:
    """A round house up in a tree, with a balcony around it."""
    st = b.style
    r, y, h = b.pick((3, 6, 4), (4, 8, 4), (5, 10, 5))
    great_trunk(b, 1.2, y)
    for a in range(8):                     # struts below the floor
        x, z = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
        line(b, (x, y - 3, z), (x * (r + 1), y, z * (r + 1)), bark(b))
    b.disc(0, 0, r + 2, y, y, B.full(st.floor)), b.disc(0, 0, r + 2, y + 1, y + 1, b.fence(), inner=r + 1.2)
    b.disc(0, 0, r, y + 1, y + h, "air"), b.disc(0, 0, r, y + 1, y + h, "smooth_quartz", inner=r - .9)
    for x, z in ((r, 0), (-r, 0), (0, -r)):
        b.fill(x, y + 2, z, x, y + 3, z, "green_stained_glass")
    b.disc(0, 0, r + .8, y + h, y + h, bark(b), inner=r + .1), b.disc(0, 0, r, y + h, y + h, B.full(st.floor))
    cone(b, 0, 0, r + 1, y + h + 1, leaf(b), leaf(b), 1.2)
    b.door(0, y + 1, r)
    room = Room(b, -r + 1, -r + 1, r - 1, r - 1, y + 1, h - 1)
    hall(b, room, 0, r - 1)
    furnish(room, ["lamp", "bed:lime", "chest:" + STORE, "shelf", "crafting_table", "plant", "barrel:" + STORE, "table"][:b.pick(5, 7, 8)])
    z = r + 2                              # the way up, at the edge of the balcony
    b.fill(1, 0, z + 1, 1, y, z + 1, "air")
    b.fill(1, 1, z, 1, y, z, bark(b)), climb(b, 1, z + 1, 1, y), b.set(1, y + 1, z, "air"), b.drop(1, 0, z + 1)
    b.entry = (1, z + 2)
    surroundings(b, 2, trees=1)
    flowers(b, r + 3)


@kind("elf_tower", WOOD)
def elf_tower(b: Build) -> None:
    """A slender white tower wound with leaves."""
    r, h = b.pick((2, 12), (3, 15), (3, 18))
    white = [("smooth_quartz", 6), ("calcite", 2)]
    tower(b, 0, 0, r, h, white, "birch_planks", "prismarine_bricks", "quartz_block", 2.2, ["chest:village/village_fletcher", "bed:lime", "fletching_table", "barrel:" + STORE, "shelf", "lectern", "chest:" + BOOKS, "shelf"], "lime_stained_glass_pane")
    for y in (5, 10, 15):
        if y < h - 2:
            b.disc(0, 0, r + 1, y, y, b.slab("smooth_quartz", "top"), inner=r + .2)
    b.disc(0, 0, r + 1.4, h, h, "smooth_quartz", inner=r + .2), b.disc(0, 0, r + 1.4, h + 1, h + 1, "birch_fence", inner=r + .9)
    for i in range(h * 3):                 # a spiral of leaves
        a = i * .32
        x, z, y = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1)), 1 + i // 3
        if y < h and not (y < 4 and z > 0 and abs(x) < 2):
            b.set(x, y, z, leaf(b), keep=True)
    b.entry = (0, r + 1)
    surroundings(b, 3, trees=2)
    flowers(b, r + 3)


@kind("elf_palace", WOOD)
def elf_palace(b: Build) -> None:
    """Three spires, joined by bridges, over a hall that is open to the wood."""
    r, w, h = b.pick((5, 7, 9), (6, 9, 11), (7, 11, 13))
    white = [("smooth_quartz", 8), ("calcite", 2)]
    b.disc(0, 0, r + 1, 0, 0, "polished_diorite"), b.disc(0, 0, r, 1, 6, "air")
    n = 12
    for i in range(n):                     # columns with arches of leaves
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 1, z, x, 5, z, "quartz_pillar[axis=y]")
    b.disc(0, 0, r + 1, 6, 6, white), b.disc(0, 0, r + .5, 5, 5, leaf(b), inner=r - .6, keep=True)
    for i in range(r + 1):                 # a dome of green copper
        b.disc(0, 0, math.sqrt(max(0, r * r - i * i)), 7 + i, 7 + i, "waxed_oxidized_cut_copper")
    b.fill(0, 7 + r, 0, 0, 9 + r, 0, "end_rod[facing=up]")
    for s in (-1, 1):
        tower(b, s * (w + 1), -1, 2, h, white, "birch_planks", "waxed_oxidized_cut_copper", "quartz_block", 2.2, ["chest:" + STORE, "bed:lime", "shelf", "chest:" + BOOKS], "lime_stained_glass_pane")
        b.fill(s * (r + 1), 6, -2, s * (w - 1), 6, 0, "smooth_quartz")
    tower(b, 0, -r - 2, 2, h + 5, white, "birch_planks", "waxed_oxidized_cut_copper", "quartz_block", 2.4, ["chest:" + BOOKS, "enchanting_table", "bed:lime", "shelf"], "lime_stained_glass_pane", door="")
    b.fill(0, 1, -r, 0, 2, -r, "air")
    b.set(0, 1, -2, "smooth_quartz_stairs[facing=north]"), b.fill(0, 1, -3, 0, 2, -3, "smooth_quartz"), b.set(-1, 1, -3, "potted_azalea_bush"), b.set(1, 1, -3, "potted_azalea_bush")
    b.lamp(0, 5, 0, hanging=True), b.chest(-3, 1, -2, "south", STORE), b.set(3, 1, -2, "lectern[facing=south]")
    b.entry = (0, r + 2)
    surroundings(b, 2, trees=2)
    flowers(b, 14)


@kind("unicorn_glade", WOOD)
def unicorn_glade(b: Build) -> None:
    """A white statue among flowers, by a still pool."""
    r = b.pick(6, 9, 12)
    st = b.style
    b.disc(0, 0, r, 0, 0, [("moss_block", 1), ("grass_block", 2)] if st.ground == "grass_block" else st.ground), b.disc(0, 0, r, -1, -1, st.under)
    pool(b, round_cells(b.pick(1.5, 2.4, 3.2), .5, b, r // 2, r // 3), 0, "water", "moss_block")
    x0, k = -r // 2 + 1, b.pick(0, 1, 1)
    q = [("smooth_quartz", 1)]
    y = 3 + k
    b.fill(x0 - 2, y, -1, x0 + 2, y + 1 + k, 0, q)             # body, legs, neck, head and horn
    for x in (x0 - 2, x0 + 2):
        for z in (-1, 0):
            b.fill(x, 1, z, x, y, z, q)
    b.fill(x0 + 2, y + 2, -1, x0 + 3, y + 4 + k, 0, q), b.fill(x0 + 3, y + 4 + k, -1, x0 + 5, y + 5 + k, 0, q), b.fill(x0 + 1, y + 2 + k, -1, x0 + 1, y + 5 + k, 0, "pink_wool"), b.fill(x0 + 2, y + 5 + k, -1, x0 + 2, y + 5 + k, 0, "pink_wool")
    b.fill(x0 - 3, y - 1, -1, x0 - 3, y + 1 + k, 0, "pink_wool"), b.set(x0 + 5, y + 5 + k, -1, "black_concrete"), b.set(x0 + 5, y + 5 + k, 0, "black_concrete"), b.fill(x0 + 5, y + 6 + k, 0, x0 + 5, y + 8 + k, 0, "end_rod[facing=up]")
    n = b.pick(6, 9, 12)
    for i in range(n):                     # a ring of low stones and lights
        a = i * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.set(x, 0, z, st.under), b.set(x, 1, z, "calcite"), b.set(x, 2, z, "candle[candles=3,lit=true]" if i % 2 else "sea_lantern")
    b.entry = None
    surroundings(b, 2, trees=b.pick(2, 4, 5), lamps=0)
    flowers(b, r, .4)


@kind("ent", WOOD)
def ent(b: Build) -> None:
    """An old tree that walks, with a beard of moss."""
    k = b.pick(0, 1, 2)
    h, r = 6 + 2 * k, 1.4 + .6 * k
    leg = r + .6
    for s in (-1, 1):
        for y in range(0, h + 1):
            b.disc(round(s * leg), 0 if s > 0 else 1, .9 + .35 * k * (y < h), y, y, bark(b))
        for dx, dz in ((s, 1), (s, 2), (0, 3), (-s, 2)):
            line(b, (s * leg, 1, 1), (s * leg + dx * (2 + k), 0, dz * (1 + k * .5)), bark(b))
    top = h + 6 + 3 * k
    for y in range(h, top + 1):            # the body leans back a little
        b.disc(0, 0, r + 1 + (.4 if y < h + 3 else 0), y, y, bark(b))
    fz = round(r + 1)                      # the face
    e = top - 1 - k
    for s in (-1, 1):
        x = s * max(1, round(r * .7))
        b.set(x, e, fz, "shroomlight"), b.set(x, e + 1, fz + 1, bark(b, "x")), b.set(x, e + 1, fz, bark(b))
    b.fill(0, e - 1, fz, 0, e, fz + 1, bark(b)), b.fill(-1, e - 2, fz + 1, 1, e - 2, fz + 1, "moss_block"), b.fill(-1, e - 3 - k, fz + 1, 1, e - 3, fz + 1, leaf(b)), b.set(0, e - 4 - k, fz + 1, leaf(b))
    b.fill(-1, e - 3, fz, 1, e - 2, fz, bark(b))
    for s in (-1, 1):                      # arms: one is raised, the other holds a lantern
        a, c = (s * r, top - 2, 0), (s * (r + 4 + k), top - 3 + (4 if s > 0 else -2), 2)
        line(b, a, c, bark(b), .6 if k else 0)
        for d in ((s * 2, 2, 1), (s * 2, 0, 1), (0, 2, 2)):
            line(b, c, tuple(c[i] + d[i] * (1 if s > 0 else .8) for i in range(3)), bark(b))
        if s > 0:
            crown(b, round(c[0]) + 1, round(c[1]) + 3, 2, 2)
        else:
            b.set(round(c[0]), round(c[1]) - 1, 2, "lantern[hanging=true]")
    crown(b, 0, top + 2, -1, r + 3 + k, 2.5 + k), crown(b, -2 - k, top + 3, 1, 2 + k), crown(b, 2 + k, top + 4, -1, 2 + k)
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)
    flowers(b, 8, .15)


@kind("moon_well", WOOD)
def moon_well(b: Build) -> None:
    """A round pool that shines, under a silver crescent."""
    r = b.pick(4, 6, 8)
    b.disc(0, 0, r + 2, 0, 0, [("polished_diorite", 3), ("calcite", 1)]), b.disc(0, 0, r + 1, 1, 1, "smooth_quartz", inner=r - .1)
    b.disc(0, 0, r, -1, -1, [("sea_lantern", 1), ("prismarine_bricks", 3), ("light_blue_concrete", 1)]), b.disc(0, 0, r + 1, -1, -1, "prismarine_bricks", inner=r + .3)
    b.disc(0, 0, r - .1, 0, 0, "water"), b.disc(0, 0, r + 1.3, 0, 0, "smooth_quartz", inner=r)
    n = b.pick(4, 6, 8)
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * (r + 2)), round(math.sin(a) * (r + 2))
        h = b.pick(4, 5, 6)
        b.fill(x, 0, z, x, h, z, "quartz_pillar[axis=y]"), b.set(x, h + 1, z, "sea_lantern"), b.set(x, h + 2, z, "amethyst_cluster[facing=up]")
    R = b.pick(4, 5, 7)                    # the crescent stands behind the pool
    cy, z = R + 3, -r - 2
    b.fill(-1, 0, z - 1, 1, 3, z + 1, "smooth_quartz")
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            if math.hypot(x, y) <= R + .3 and math.hypot(x - R * .35, y - R * .5) > R * .8:
                b.set(x, cy + y, z, "sea_lantern" if b.chance(.12) else "iron_block" if (x + y) % 3 == 0 else "smooth_quartz")
    b.fill(0, 1, r + 1, 0, 1, r + 1, "smooth_quartz_stairs[facing=north]")
    b.entry = (0, r + 3)
    surroundings(b, 2, trees=2, lamps=0)
    flowers(b, r + 5)


@kind("living_gate", WOOD)
def living_gate(b: Build) -> None:
    """Two trees lean on each other and make a way through."""
    w, h = b.pick((3, 7), (4, 9), (6, 12))
    r = b.pick(1, 1.5, 2.2)
    for s in (-1, 1):
        prev = (s * (w + 2), 0, 0)
        for i in range(1, 9):
            t = i / 8
            now = (s * (w + 2 - (w + 2) * t ** 2.2), h * math.sin(t * math.pi / 2), math.sin(t * 3) * s * .8)
            line(b, prev, now, bark(b), max(.4, r * (1 - t * .5)))
            prev = now
        for a in range(4):
            line(b, (s * (w + 2), 2, 0), (s * (w + 2) + math.cos(a * 1.57 + .7) * (r + 2), 0, math.sin(a * 1.57 + .7) * (r + 2)), bark(b))
        crown(b, s * (w + 2), h + 1, 0, b.pick(2.4, 3.4, 4.4)), crown(b, s * (w // 2), h + 3, 0, b.pick(2.4, 3.2, 4.2))
    crown(b, 0, h + 3, 0, b.pick(2, 3, 4))
    b.fill(-1, 0, -3, 1, 0, 4, b.style.path)
    b.fill(0, h - 2, 0, 0, h - 1, 0, "chain[axis=y]"), b.set(0, h - 3, 0, "lantern[hanging=true]"), b.set(0, h, 0, bark(b))
    for s in (-1, 1):
        for z in (-3, 4):
            b.set(s * 2, 0, z, b.style.under), b.set(s * 2, 1, z, "calcite"), b.set(s * 2, 2, z, "sea_lantern")
    b.entry = (0, 5)
    surroundings(b, 2, trees=1, lamps=0)
    flowers(b, 8, .3)
