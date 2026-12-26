"""What a hero finds on the way: shrines, wells, hoards and those who trade or beg."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .kinds import kind
from .parts import plant, surroundings
from .places import CAVES, END, GREEN, LAND, NETHER
from .shapes import blob, line, pool, rock, round_cells

ALL = (*LAND, *CAVES, *NETHER, *END)
OPEN = tuple(b for b in LAND if b not in ("mushroom",))
RUNE = ("sea_lantern", "ochre_froglight[axis=y]", "verdant_froglight[axis=y]", "pearlescent_froglight[axis=y]")


def paved(b: Build, r: float, stuff=None) -> None:
    b.disc(0, 0, r, 0, 0, stuff or b.aged(b.style.stone))


def stones(b: Build, r: float, n: int, high: int, stuff, top: str = "") -> None:
    for i in range(n):
        a = (i + .5) * 2 * math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.set(x, 0, z, b.mix(stuff))
        b.fill(x, 1, z, x, high, z, stuff)
        if top:
            b.set(x, high + 1, z, top)


@kind("learning_stone", ALL)
def learning_stone(b: Build) -> None:
    """A stone with bright letters; who reads them knows more."""
    w, h, r = b.pick((2, 6, 5), (3, 9, 7), (4, 13, 9))
    paved(b, r), b.fill(-w - 1, 1, -2, w + 1, 1, 2, b.aged(b.style.stone))
    stuff = [("deepslate_tiles", 4), ("cracked_deepslate_tiles", 1)]
    for y in range(2, h + 2):
        q = w - max(0, y - h + 1)
        b.fill(-q, y, -1, q, y, 1 if y < h else 0, stuff)
    glow = b.rng.choice(RUNE)
    for y in range(4, h, 2):               # lines of letters
        for x in range(-w + 1, w):
            if b.chance(.7) or x == 0:
                b.set(x, y, 1, glow)
    stones(b, r - 1, b.pick(4, 6, 8), 2, b.aged(b.style.stone), "candle[candles=3,lit=true]")
    b.set(0, 1, 3, B.full(b.style.base)), b.set(0, 2, 3, "lectern[facing=south]")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("knowledge_tree", (*GREEN, "lush_caves", "mushroom", "crimson_forest", "warped_forest"))
def knowledge_tree(b: Build) -> None:
    """Books grow in this tree, and an old face looks out of the bark."""
    st = b.style
    r, h = b.pick((1.4, 7), (2.2, 9), (3, 13))
    wood = st.tree[0] if st.tree[0] in B.WOODS else "oak"
    leaves = B.leaves(st.tree[1] if st.tree[1] in B.WOODS else "oak")
    for y in range(0, h + 1):
        b.disc(0, 0, r + (1 if y < 1 else .5 if y < 2 else 0), y, y, b.post("y", wood))
    for a in range(6):
        c, s = math.cos(a * 1.05 + .5), math.sin(a * 1.05 + .5)
        line(b, (c * r, 1, s * r), (c * (r + 3), 0, s * (r + 3)), b.post("y", wood))
        end = (c * (r + b.pick(2, 4, 5)), h + 1 + a % 2, s * (r + b.pick(2, 4, 5)))
        line(b, (0, h - 1, 0), end, b.post("y", wood)), blob(b, *map(round, end), b.pick(1.6, 2.4, 3), b.pick(1.3, 1.8, 2.4), b.pick(1.6, 2.4, 3), leaves, keep=True)
        x, z = round(end[0]), round(end[2])  # a lamp or books on each bough
        y = min(y for y in range(h - 4, h + 6) if not b.empty(x, y, z)) - 1
        b.set(x, y, z, "bookshelf" if a % 2 else "lantern[hanging=true]")
    blob(b, 0, h + 3, 0, r + b.pick(2, 3, 4), b.pick(2.4, 3.4, 4.4), r + b.pick(2, 3, 4), [(leaves, 12), ("bookshelf", 1), ("shroomlight", .4)], keep=True)
    f, e = round(r), h // 2 + 1
    k = max(1, round(r * .6))
    for s in (-1, 1):
        b.set(s * k, e, f, "shroomlight"), b.set(s * k, e + 1, f + 1, b.post("x", wood)), b.set(s * k, e + 1, f, b.post("y", wood))
    b.set(0, e - 1, f + 1, b.post("y", wood)), b.fill(-k, e - 2, f, k, e - 2, f, "black_concrete"), b.set(0, e - 1, f, b.post("y", wood))
    b.set(3, 0, f + 3, st.under), b.set(3, 1, f + 3, "lectern[facing=south]"), b.set(-3, 0, f + 3, st.under), b.set(-3, 1, f + 3, "bookshelf")
    b.entry = None
    surroundings(b, 2, lamps=0)


@kind("youth_fountain", (*OPEN, "mushroom", "lush_caves"))
def youth_fountain(b: Build) -> None:
    """Pink water-light falls from a shell of quartz."""
    r = b.pick(4, 6, 8)
    b.disc(0, 0, r + 1, 0, 0, "smooth_quartz"), b.disc(0, 0, r, 0, 0, "water"), b.disc(0, 0, r + 1, -1, -1, [("pink_concrete", 3), ("pearlescent_froglight[axis=y]", 1)])
    b.disc(0, 0, r + 1.3, 1, 1, "smooth_quartz", inner=r - .1)
    n = b.pick(1, 2, 3)
    y = 0
    for i in range(n):                     # bowls, each with water that runs over
        q = (r - 2) * (1 - i / (n + .6))
        b.fill(0, y, 0, 0, y + 3, 0, "quartz_pillar[axis=y]"), b.disc(0, 0, q - .8, y + 3, y + 3, "smooth_quartz"), b.disc(0, 0, q, y + 4, y + 4, "smooth_quartz"), b.disc(0, 0, q - .9, y + 4, y + 4, "pearlescent_froglight[axis=y]"), b.disc(0, 0, q, y + 5, y + 5, "smooth_quartz_slab[type=bottom]", inner=q - .9)
        for a in range(4):
            c, s = ((1, 0), (-1, 0), (0, 1), (0, -1))[a]
            x, z = c * (math.floor(q + .3) + 1), s * (math.floor(q + .3) + 1)
            b.fill(x, max(1, y + (1 if not i else 2)), z, x, y + 4, z, "pink_stained_glass")
        y += 4
    b.set(0, y + 1, 0, "smooth_quartz"), b.set(0, y + 2, 0, "pink_stained_glass"), b.set(0, y + 3, 0, "end_rod[facing=up]")
    for i in range(b.pick(4, 6, 8)):
        a = (i + .5) * 2 * math.pi / b.pick(4, 6, 8)
        x, z = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1))
        b.set(x, 1, z, "smooth_quartz"), b.set(x, 2, z, "potted_pink_tulip")
    b.entry = None
    surroundings(b, 2, trees=2, lamps=0)


@kind("star_axis", ALL)
def star_axis(b: Build) -> None:
    """Rings of metal turn around a star."""
    r = b.pick(4, 6, 9)
    cy = r + 4
    paved(b, r + 1, "polished_deepslate"), b.disc(0, 0, r - 1, 1, 1, "polished_blackstone_bricks"), b.disc(0, 0, 1.4, 1, cy - r, "polished_blackstone_bricks"), b.fill(0, 1, 0, 0, cy - 2, 0, "polished_deepslate_wall")
    blob(b, 0, cy, 0, r / 3.4, r / 3.4, r / 3.4, [("sea_lantern", 3), ("diamond_block", 1)])
    for k, (stuff, tilt, turn) in enumerate((("waxed_copper_block", 0, 0), ("gold_block", 1.1, .6), ("waxed_oxidized_copper", 1.2, 2.4))):
        q = r - k * (.9 if r > 5 else .5)
        for i in range(round(q * 12)):
            a = i * 2 * math.pi / round(q * 12)
            u, v = math.cos(a) * q, math.sin(a) * q
            x, y, z = (u, v, 0) if k == 0 else (u, v * math.cos(tilt), v * math.sin(tilt))
            x, z = x * math.cos(turn) - z * math.sin(turn), x * math.sin(turn) + z * math.cos(turn)
            b.set(round(x), round(cy + y), round(z), stuff)
    b.fill(0, 1, 0, 0, cy - round(r), 0, "polished_blackstone_bricks"), line(b, (-r * .7, cy - r * .7, 0), (r * .7, cy + r * .7, 0), "lightning_rod[facing=up]", keep=True)
    for x, z in ((r, 0), (-r, 0), (0, r), (0, -r)):
        b.set(x, 1, z, "polished_blackstone_bricks"), b.set(x, 2, z, "sea_lantern")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("monolith", ALL)
def monolith(b: Build) -> None:
    """Two stones with a way to somewhere else between them."""
    w, h, r = b.pick((2, 8, 5), (3, 11, 7), (4, 15, 9))
    paved(b, r), b.disc(0, 0, r - 1.5, 0, 0, [("obsidian", 2), ("crying_obsidian", 1), ("polished_blackstone", 2)])
    glow = b.rng.choice(("purple", "blue", "lime", "red", "cyan"))
    for s in (-1, 1):
        for y in range(1, h + 1):
            x = s * (w + 1 - (1 if y > h * .75 else 0))
            b.fill(x, y, -1, x + s, y, 1 if y < h - 1 else 0, [("obsidian", 4), ("crying_obsidian", 1)])
            if y % 2 == 0 and y < h - 1:
                b.set(x, y, 1, RUNE[y // 2 % 4]) if y % 4 == 0 else None
    for y in range(1, h - 1):
        b.fill(-w + (y > h * .75), y, 0, w - (y > h * .75), y, 0, glow + "_stained_glass")
    b.fill(-w, h - 1, -1, w, h, 0, [("obsidian", 3), ("crying_obsidian", 1)]), b.set(0, h + 1, 0, "end_rod[facing=up]")
    for i in range(b.pick(3, 5, 7)):
        a = i * 2 * math.pi / b.pick(3, 5, 7) + .5
        x, z = round(math.cos(a) * (r - 1)), round(math.sin(a) * (r - 1))
        if b.empty(x, 1, z):
            b.set(x, 1, z, "obsidian"), b.set(x, 2, z, "amethyst_cluster[facing=up]")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("key_tent", ALL)
def key_tent(b: Build) -> None:
    """The tent of the keymaster, in the colour of one of the border gates."""
    r, h = b.pick((3, 6), (4, 8), (6, 11))
    dye = b.rng.choice(("red", "blue", "green", "orange", "purple", "light_blue", "brown", "black"))
    b.disc(0, 0, r + 1, 0, 0, b.style.path if B.is_full(b.style.path) else b.style.under), b.disc(0, 0, r, 0, 0, B.full(b.style.floor))
    for y in range(1, h + 1):
        q = r if y < 4 else r * (1 - (y - 3) / (h - 2)) + .5
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                far = math.hypot(x, z)
                if far <= q + .3:
                    b.set(x, y, z, (dye if int((math.atan2(z, x) + 3.3) * 8 / 6.6 * 1.05) % 2 else "white") + "_wool" if far > q - .9 or y > h - 2 else "air")
    b.disc(0, 0, r + .9, 4, 4, dye + "_wool", inner=r + .2)
    b.fill(0, 1, 0, 0, h, 0, b.fence()), b.set(0, h + 1, 0, "gold_block"), b.set(0, h + 2, 0, b.fence()), b.fill(1, h + 2, 0, 2, h + 2, 0, dye + "_wool"), b.set(0, h + 3, 0, b.fence())
    b.fill(0, 1, r - 1, 0, 2, r, "air")
    b.set(1, 1, 0, "lantern")
    b.chest(-r + 1, 1, 0, "east", "village/village_cartographer"), b.set(r - 1, 1, 0, "cartography_table"), b.bed(-1, 1, -r + 2, "east", dye) if r > 3 else None
    x = r + 2                              # a big golden key by the way in
    b.fill(x, 0, r, x, 0, r, b.style.under), b.fill(x, 1, r, x, 5, r, "gold_block"), b.ring(x - 1, r, x + 1, r, 5, 5, "gold_block"), b.fill(x - 1, 5, r, x + 1, 7, r, "gold_block"), b.set(x, 6, r, "air"), b.set(x + 1, 1, r, "gold_block"), b.set(x + 1, 3, r, "gold_block")
    b.entry = (0, r + 1)
    surroundings(b, 2, trees=1, lamps=0)


@kind("border_gate", ALL)
def border_gate(b: Build) -> None:
    """A wall that opens only for those who have been to the tent of its colour."""
    half, h = b.pick((6, 7), (9, 9), (13, 11))
    dye = b.rng.choice(("red", "blue", "green", "orange", "purple", "light_blue", "brown", "black"))
    wall = b.aged(b.style.stone)
    b.fill(-half, 0, -1, half, h - 3, 1, wall)
    for x in range(-half, half + 1):
        if x % 2 == 0:
            b.set(x, h - 2, 1, b.mix(wall)), b.set(x, h - 2, -1, b.mix(wall))
    for s in (-1, 1):
        for x0 in (s * 4,) + ((s * half,) if half > 6 else ()):
            b.fill(x0 - 1, 0, -2, x0 + 1, h, 2, wall), b.fill(x0 - 1, h, -2, x0 + 1, h, 2, dye + "_concrete"), b.set(x0, h + 1, 0, B.full(b.style.accent)), b.set(x0, h + 2, 0, "sea_lantern")
            b.set(x0, h - 3, 3, dye + "_wall_banner[facing=south]"), b.set(x0, h - 3, -3, dye + "_wall_banner[facing=north]")
    b.fill(-2, 1, -1, 2, h - 3, 1, "air"), b.fill(-2, 1, 0, 2, h - 3, 0, "iron_bars"), b.fill(-2, h - 3, -1, 2, h - 1, 1, wall), b.fill(-1, h - 2, 1, 1, h - 2, 1, dye + "_concrete")
    b.fill(0, h - 3, 1, 0, h - 1, 1, "gold_block")
    b.fill(-2, 0, -4, 2, 0, 4, b.aged(b.style.base))
    for s in (-1, 1):
        for z in (-4, 4):
            b.fill(s * 2, 1, z, s * 2, 1, z, b.mix(wall)), b.set(s * 2, 2, z, "lantern")
    b.entry = (0, 5)
    surroundings(b, 1, trees=1, lamps=0)


@kind("swan_pond", (*GREEN, "lush_caves"))
def swan_pond(b: Build) -> None:
    """Two white swans, willows and a small landing."""
    st = b.style
    r = b.pick(6, 9, 12)
    b.disc(0, 0, r + 1.5, -1, -1, st.under), b.disc(0, 0, r + 1.5, 0, 0, st.ground)
    pool(b, round_cells(r - 1.5, .9, b), 0, "water", [(st.under, 2), ("clay", 1), ("gravel", 1)])
    for cx, cz in ((-r // 2, -1), (r // 4, 3), (0, -r // 2))[:b.pick(1, 2, 3)]:
        q = "white_wool"
        k = b.pick(0, 1, 1)
        b.fill(cx - 1 - k, 0, cz - 1, cx + 1 + k, 0, cz + 1, q), b.fill(cx - 1 - k, 1, cz - 1, cx + k, 1, cz + 1, q), b.fill(cx - 1 - k, 2, cz - 1, cx - 1, 2, cz - 1, q), b.fill(cx - 1 - k, 2, cz + 1, cx - 1, 2, cz + 1, q)
        cells = [(cx + 1 + k, 1, cz), (cx + 2 + k, 1, cz), (cx + 2 + k, 2, cz), (cx + 1 + k, 3, cz), (cx + 1 + k, 4, cz), (cx + 2 + k, 4, cz)]
        for x, y, z in cells:
            b.set(x, y, z, q)
        b.set(cx + 1 + k, 2, cz, q), b.set(cx + 3 + k, 4, cz, "orange_terracotta")
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if b.get(x, 0, z).name == "water" and b.empty(x, 1, z) and b.chance(.07):
                b.set(x, 1, z, "lily_pad")
            elif b.get(x, 0, z).name == st.ground and b.chance(.3):
                plant(b, x, 1, z, b.rng.choice(("blue_orchid", "lily_of_the_valley", "tall_grass", "fern")))
    for z in range(r - 4, r + 1):          # the landing
        b.set(r // 2, 1, z, b.slab(st.floor)), b.set(r // 2 + 1, 1, z, b.slab(st.floor))
    for z in (r - 4, r):
        b.fill(r // 2 - 1, -1 if z < r else 0, z, r // 2 - 1, 1, z, B.full(st.floor)), b.set(r // 2 - 1, 2, z, "lantern")
    b.entry = None
    surroundings(b, 1, trees=b.pick(1, 2, 3), lamps=0)


@kind("treasure_hoard", ALL)
def treasure_hoard(b: Build) -> None:
    """Gold, jewels and chests in a heap, and the bones of the one who came before."""
    r, h = b.pick((4, 3), (6, 5), (9, 7))
    b.disc(0, 0, r + 2, 0, 0, rock(b))
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z) / r
            if far <= 1:
                top = round(h * (1 - far) ** 1.3 + b.rng.uniform(-.3, .6))
                for y in range(1, top + 1):
                    b.set(x, y, z, b.rng.choices(("gold_block", "raw_gold_block", "emerald_block", "diamond_block", "redstone_block", "lapis_block"), (8, 3, .3, .2, .2, .3))[0])
    top = max(y for x, y, z in b.cells if (x, z) == (0, 0))
    b.set(0, top + 1, 0, "gold_block"), b.fill(0, top + 2, 0, 0, top + 4, 0, "lightning_rod[facing=up]"), b.fill(-1, top + 4, 0, 1, top + 4, 0, "iron_bars"), b.set(0, top + 4, 0, "iron_bars"), b.set(0, top + 5, 0, "end_rod[facing=up]")
    for i in range(b.pick(2, 3, 5)):
        a = i * 2 * math.pi / b.pick(2, 3, 5) + .8
        x, z = round(math.cos(a) * r * .75), round(math.sin(a) * r * .75)
        y = max((y for xx, y, zz in b.cells if (xx, zz) == (x, z)), default=0) + 1
        b.chest(x, y, z, ("east" if math.cos(a) > .5 else "west" if math.cos(a) < -.5 else "south"), "simple_dungeon" if i else "buried_treasure")
    x = -r - 1
    b.set(x, 1, 1, "skeleton_skull[rotation=6]"), b.set(x, 1, 2, "bone_block[axis=z]"), b.set(r + 1, 1, 0, "decorated_pot[facing=south]"), b.set(r, 1, 1, "decorated_pot[facing=west]") if b.empty(r, 1, 1) else None
    b.entry = None
    surroundings(b, 1, lamps=0)


@kind("merchant_wagon", OPEN)
def merchant_wagon(b: Build) -> None:
    """A house on wheels, its side let down as a counter."""
    st = b.style
    w, d = b.pick((3, 2), (4, 2), (6, 3))
    dye = b.rng.choice(("red", "green", "blue", "purple", "orange"))
    planks = B.full(st.floor)
    b.fill(-w, 2, -d, w, 2, d, planks), b.fill(-w, 3, -d, w, 5, d, "air"), b.ring(-w, -d, w, d, 3, 5, dye + "_terracotta")
    for x in (-w, w):
        for z in (-d, d):
            b.fill(x, 2, z, x, 5, z, b.post())
    for x in range(-w - 1, w + 2):         # a round roof
        for z in range(-d - 1, d + 2):
            y = 6 if abs(z) > d - 1 else 7
            b.set(x, y, z, (dye if x % 2 else "white") + "_wool")
            if y == 7 and abs(z) == d - 1:
                b.set(x, 6, z, (dye if x % 2 else "white") + "_wool")
    for x in (-w + 1, w - 1):              # wheels
        for z in (-d - 1, d + 1):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    b.set(x + dx, 2 + dy, z, planks if dx or dy else "iron_block") if abs(dx) + abs(dy) < 2 or w > 3 else None
        b.fill(x, 2, -d, x, 2, d, planks)
    b.disc(0, 0, w + 3, 0, 0, st.path if B.is_full(st.path) else st.ground)
    b.fill(-1, 4, d, 1, 4, d, "air"), b.fill(-1, 3, d, 1, 3, d, planks), b.fill(-1, 3, d + 1, 1, 3, d + 1, b.slab(st.floor, "top")), b.set(-1, 4, d, "potted_poppy"), b.set(1, 4, d, "lantern"), b.set(-1, 4, d + 1, "cake"), b.set(1, 4, d + 1, "melon")
    b.fill(-w, 3, 0, -w, 4, 0, "air"), b.set(-w - 1, 2, 0, b.stair(st.floor, "east")), b.set(-w - 2, 1, 0, b.stair(st.floor, "east")), b.set(-w - 1, 1, 0, planks)
    b.chest(w - 1, 3, -d + 1, "west", "village/village_cartographer"), b.barrel(w - 1, 3, 0, "up", "village/village_plains_house"), b.bed(-1, 3, -d + 1, "west", dye) if w > 3 else None
    b.set(0, 5, 0, "lantern[hanging=true]"), b.set(0, 6, 0, "white_wool") if d < 3 else b.set(0, 6, 0, planks)
    b.fill(w + 1, 2, -1, w + 4, 2, -1, b.post("x")), b.fill(w + 1, 2, 1, w + 4, 2, 1, b.post("x")), b.fill(w + 4, 0, -1, w + 4, 1, 1, st.path if B.is_full(st.path) else st.ground), b.fill(w + 4, 1, -1, w + 4, 1, 1, "hay_block[axis=z]")
    for i in range(b.pick(2, 3, 5)):
        b.set(-w + i, 1, d + 4, b.rng.choice(("barrel[facing=up]", "pumpkin", "hay_block[axis=y]", "melon"))), b.set(-w + i, 0, d + 4, st.path if B.is_full(st.path) else st.ground)
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("wishing_idol", ALL)
def wishing_idol(b: Build) -> None:
    """A round stone fellow with a bowl for gifts."""
    k = b.pick(1, 1.5, 2.1)
    p = lambda v: round(v * k)  # noqa: E731
    stuff = [("stone_bricks", 3), ("mossy_stone_bricks", 1), ("cracked_stone_bricks", 1)] if not b.style.hot else [("polished_blackstone_bricks", 4), ("gilded_blackstone", 1)]
    paved(b, p(4.5)), b.disc(0, 0, p(3.2), 1, 1, stuff)
    blob(b, 0, p(4), 0, 3 * k, 2.8 * k, 2.4 * k, stuff), blob(b, 0, p(7.6), 0, 2.2 * k, 2 * k, 1.9 * k, stuff)
    for q in [q for q in b.cells if q[1] < 0]:
        b.drop(*q)
    front = lambda x, y: next((z for z in range(p(5), 0, -1) if not b.empty(x, y, z)), 1)  # noqa: E731
    for s in (-1, 1):
        x, y = s * max(1, p(.9)), p(8)
        z = front(x, y)
        b.set(x, y, z, "emerald_block"), b.set(x, y + 1, z, b.mix(stuff)), b.fill(s * p(2.2), p(7), 0, s * p(2.6), p(8.2), 0, "gold_block")
        line(b, (s * p(2.8), p(5), 0), (s * p(2), p(3), p(2.8)), stuff, .4), blob(b, s * p(2), 1, p(2.4), 1.2 * k, .8 * k, 1.2 * k, stuff)
    for q in [q for q in b.cells if q[1] < 0]:
        b.drop(*q)
    y = p(6.6)
    for x in range(-max(1, p(.9)), max(1, p(.9)) + 1):
        b.set(x, y, front(x, y), "black_concrete")
    b.disc(0, p(3.4), p(1), p(2.6), p(2.6), "gold_block"), b.fill(0, 1, p(3.4), 0, p(2.6), p(3.4), stuff), b.set(0, p(2.6) + 1, p(3.4), "candle[candles=4,lit=true]")
    b.disc(0, 0, 1.2 * k, p(9.6), p(9.6), "gold_block"), b.set(0, p(9.6) + 1, 0, "emerald_block")
    b.chest(p(3) + 1, 1, p(3), "south", "jungle_temple")
    b.set(p(3) + 1, 0, p(3), b.mix(stuff))
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("refugee_camp", OPEN)
def refugee_camp(b: Build) -> None:
    """Patched tents, a cart and a pot on the fire."""
    st = b.style
    R, n = b.pick((5, 3), (7, 5), (10, 7))
    b.disc(0, 0, R, 0, 0, [(st.ground, 4), ("coarse_dirt", 2)] if "sand" not in st.ground else st.ground)
    b.set(0, 0, 0, "cobblestone"), b.set(0, 1, 0, "campfire[lit=true]"), b.set(0, 1, 2, b.post("x")), b.set(-2, 1, 0, b.post("z")), b.set(2, 1, 0, "cauldron")
    dyes = ("brown", "gray", "light_gray", "green", "white", "orange")
    for i in range(n):
        a = i * 2 * math.pi / n - 1.2
        cx, cz = round(math.cos(a) * R), round(math.sin(a) * R)
        b.fill(cx - 2, 0, cz - 1, cx + 2, 0, cz + 1, st.ground)
        cloth = b.rng.sample(dyes, 2)
        for z in range(cz - 1, cz + 2):
            for t in range(3):
                for s in (-1, 1):
                    b.set(cx + s * (2 - t), 1 + t, z, cloth[0 if z == cz or b.chance(.2) else 1] + "_wool")
        b.fill(cx - 1, 1, cz - 1, cx + 1, 1, cz + 1, "air"), b.fill(cx, 2, cz - 1, cx, 2, cz + 1, "air")
        b.bed(cx, 1, cz + 1 if cz < 0 else cz - 1, "north" if cz < 0 else "south", b.rng.choice(dyes)) if i % 2 == 0 else b.barrel(cx, 1, cz, "up", "village/village_plains_house")
    x, z = R + 3, 0                        # the cart
    b.fill(x - 1, 2, z - 2, x + 1, 2, z + 2, B.full(st.floor)), b.fill(x - 1, 3, z - 2, x - 1, 3, z + 2, b.fence()), b.fill(x + 1, 3, z - 2, x + 1, 3, z + 2, b.fence()), b.set(x, 3, z - 1, "hay_block[axis=z]"), b.chest(x, 3, z, "south", "village/village_plains_house")
    for s in (-2, 2):
        for dz in (-1, 1):
            b.set(x + s, 1, z + dz, B.full(st.floor)), b.set(x + s, 2, z + dz, B.full(st.floor)), b.set(x + s, 0, z + dz, st.ground)
    b.fill(x, 1, z + 3, x, 1, z + 4, b.post("z")), b.set(x, 2, z + 3, b.post("z")), b.fill(x, 0, z + 3, x, 0, z + 4, st.ground)
    for i in range(3):                     # washing on a line
        b.set(-R - 2, 3, -1 + i, b.rng.choice(dyes) + "_wool") if i % 2 == 0 else None
    for z in (-2, 2):
        b.set(-R - 2, 0, z, st.ground), b.fill(-R - 2, 1, z, -R - 2, 4, z, b.fence())
    b.fill(-R - 2, 4, -1, -R - 2, 4, 1, b.fence())
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("crystal_pond", ALL)
def crystal_pond(b: Build) -> None:
    """Clear water, or fire, among crystals as high as trees."""
    st = b.style
    r = b.pick(6, 8, 11)
    b.disc(0, 0, r + 1, -1, 0, rock(b))
    pool(b, round_cells(r - 2.5, .8, b), 0, "lava" if st.hot else "water", [("amethyst_block", 1), ("calcite", 2), ("smooth_basalt", 1)])
    sets = (("amethyst_block", "purple_stained_glass"), ("light_blue_stained_glass", "blue_stained_glass"), ("magenta_stained_glass", "pink_stained_glass"), ("cyan_stained_glass", "prismarine"))
    main = b.rng.sample(sets, 2)
    n = b.pick(5, 8, 11)
    for i in range(n):
        a = i * 2 * math.pi / n + b.rng.uniform(-.2, .2)
        c, s = math.cos(a), math.sin(a)
        long = b.rng.uniform(.5, 1) * b.pick(6, 10, 15) * (1 if s < .3 else .45)
        stuff = [(main[i % 2][0], 2), (main[i % 2][1], 1)]
        base, end = (c * r, 0, s * r), (c * (r + long * .16), long, s * (r + long * .16))
        half = tuple((base[j] * 2 + end[j]) / 3 for j in range(3))
        line(b, base, half, stuff, 1.1 if r > 6 else .7), line(b, half, end, stuff, .55)
        b.set(round(c * (r - 1)), 1, round(s * (r - 1)), "amethyst_cluster[facing=up]") if b.empty(round(c * (r - 1)), 1, round(s * (r - 1))) and B.is_full(b.get(round(c * (r - 1)), 0, round(s * (r - 1))).name) else None
    for p in [p for p in b.cells if p[1] < -1]:
        b.drop(*p)
    b.disc(0, 0, 1.2, -1, 0, "calcite"), b.set(0, 1, 0, "sea_lantern"), b.set(0, 2, 0, "amethyst_cluster[facing=up]")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("elemental_altar", ALL)
def elemental_altar(b: Build) -> None:
    """Fire, water, earth and air at the four corners of one altar."""
    r, h = b.pick((5, 4), (7, 6), (10, 8))
    paved(b, r + 1), b.disc(0, 0, r, 0, 0, [("polished_deepslate", 3), ("polished_andesite", 1)]), b.disc(0, 0, r - 2, 1, 1, "polished_andesite"), b.disc(0, 0, r - 3.4, 2, 2, "polished_deepslate")
    q = round(r * .7)
    glass = {"fire": "orange_stained_glass", "water": "blue_stained_glass", "earth": "lime_stained_glass", "air": "white_stained_glass"}
    for (sx, sz), name in zip(((-1, -1), (1, -1), (-1, 1), (1, 1)), glass):
        x, z = sx * q, sz * q
        stuff = {"fire": "nether_bricks", "water": "prismarine_bricks", "earth": "mossy_cobblestone", "air": "smooth_quartz"}[name]
        b.fill(x - 1, 0, z - 1, x + 1, 1, z + 1, stuff), b.fill(x, 2, z, x, h, z, stuff), b.fill(x - 1, h + 1, z - 1, x + 1, h + 1, z + 1, stuff)
        if name == "fire":
            b.set(x, h + 2, z, "netherrack"), b.set(x, h + 3, z, "fire")
        elif name == "water":
            blob(b, x, h + 3, z, 1.2, 1.2, 1.2, [("blue_ice", 1), ("light_blue_stained_glass", 2)])
        elif name == "earth":
            b.fill(x - 1, h + 2, z - 1, x + 1, h + 2, z + 1, "moss_block" if not b.style.hot else "blackstone"), b.set(x, h + 3, z, "emerald_block")
        else:
            blob(b, x, h + 3, z, 1.5, .9, 1.2, "white_wool")
        line(b, (x - sx, 1, z - sz), (sx * 2, 2, sz * 2), glass[name])
    b.fill(0, 3, 0, 0, 3, 0, "chiseled_deepslate"), b.set(0, 4, 0, "sea_lantern"), b.set(0, 5, 0, "end_rod[facing=up]")
    b.entry = None
    surroundings(b, 1, trees=1, lamps=0)


@kind("signpost", OPEN)
def signpost(b: Build) -> None:
    """Where the roads cross: arms that point everywhere, a stone and a lantern."""
    st = b.style
    r, h = b.pick((5, 6), (7, 8), (9, 11))
    way = st.path if B.is_full(st.path) or st.path == "dirt_path" else st.ground
    b.disc(0, 0, r, 0, 0, st.ground)
    for i in range(-r, r + 1):             # four roads
        w = 1
        bend = round(math.sin(i * .5))
        b.fill(i, 0, bend - w, i, 0, bend + w, way), b.fill(-bend - w, 0, i, -bend + w, 0, i, way)
    b.disc(0, 0, 1.4, 0, 0, b.aged(st.base)), b.disc(0, 0, 1, 1, 1, b.aged(st.base)), b.fill(0, 1, 0, 0, h, 0, b.post())
    for i, y in enumerate(range(h - 1, 2, -2)):                # boards with a pointed end
        dx, dz = ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 0))[i]
        n = b.pick(3, 4, 5) - i % 2
        wood = B.full((st.floor, st.trim if st.trim in B.WOODS else "spruce")[i % 2])
        for t in range(1, n + 1):
            b.set(dx * t, y, dz * t, wood)
        b.set(-dx, y, -dz, wood), b.set(dx * (n + 1), y, dz * (n + 1), b.stair((st.floor, st.trim if st.trim in B.WOODS else "spruce")[i % 2], {(1, 0): "west", (0, 1): "north", (-1, 0): "east", (0, -1): "south"}[dx, dz]))
    b.set(0, h + 1, 0, b.fence()), b.set(0, h + 2, 0, "lantern")
    x, z = r - 2, r - 2                    # a milestone, a bench and a forgotten bundle
    b.fill(x - 1, 0, z, x, 0, z, st.ground), b.fill(x, 1, z, x, 2, z, b.aged(st.stone)), b.set(x, 3, z, b.slab(st.stone))
    b.fill(-r + 2, 1, r - 2, -r + 3, 1, r - 2, b.stair(st.floor, "south")), b.fill(-r + 2, 0, r - 2, -r + 3, 0, r - 2, st.ground), b.barrel(-r + 3, 1, -r + 3, "up", "village/village_plains_house"), b.set(-r + 3, 0, -r + 3, st.ground)
    b.entry = None
    surroundings(b, 1, trees=2, lamps=0)


@kind("sundial", ALL)
def sundial(b: Build) -> None:
    """A round field of hours and a needle that throws the shadow."""
    r = b.pick(5, 8, 11)
    b.disc(0, 0, r + 1, 0, 0, "polished_andesite"), b.disc(0, 0, r, 0, 0, [("smooth_quartz", 3), ("calcite", 1)]), b.disc(0, 0, r - 2, 0, 0, "polished_diorite"), b.disc(0, 0, r * .4, 0, 0, "waxed_cut_copper")
    for i in range(12):
        a = i * math.pi / 6
        x, z = round(math.cos(a) * (r - .4)), round(math.sin(a) * (r - .4))
        b.set(x, 0, z, "gold_block" if i % 3 == 0 else "waxed_oxidized_copper")
        if i % 3 == 0:
            x, z = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1))
            b.fill(x, 1, z, x, 2, z, "polished_andesite"), b.set(x, 3, z, "lantern")
    high = b.pick(6, 9, 13)
    for i in range(high):                  # the needle leans to the north
        z0, z1 = round(r * .5 - i * (r * 1.1) / high), round(-r * .6)
        b.fill(0, 1 + i, min(z0, z1), 0, 1 + i, z0, "waxed_copper_block" if i % 3 else "gold_block") if z0 >= z1 else None
    b.fill(0, high, round(-r * .6), 0, high + 1, round(-r * .6), "gold_block")
    b.entry = None
    surroundings(b, 2, trees=1, lamps=0)
