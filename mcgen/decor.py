"""Ornaments of squares, parks and gardens."""

from __future__ import annotations

import math

from . import blocks as B
from .blocks import State
from .build import Build
from .kinds import kind
from .parts import hip, surroundings
from .shapes import concrete, liquid, sign


# Things of the game in 16 by 16 or fewer pixels; a letter is a block.
_ITEMS = {
    "sword": ("..............##", ".............#aa", "............#aba", "...........#aba.", "..........#aba..", ".........#aba...",
              "..##....#aba....", "..#c#..#aba.....", "...#c##aba......", "...#cc#ba.......", "....#cc#........", "...w#.#cc#......",
              "..wW#...##......", "##wW............", "#cc#............", "###............."),
    "pickaxe": ("....#####.....", "...#abbba##...", "....###aabbW..", ".......#aWWw..", "........wWwba#", ".......wW##ab#", "......wW..#ab#",
                ".....wW...#ba#", "....wW....#ba#", "...wW.....#aa#", "..wW.......##.", ".wW...........", "wW............"),
    "heart": ("..##...##..", ".#rr#.#rr#.", "#rssr#rrrr#", "#rsrrrrrrd#", "#rrrrrrrrd#", ".#rrrrrrd#.", "..#rrrrd#..", "...#rrd#...",
              "....#d#....", ".....#....."),
    "creeper": ("gGggGggg", "ggGgggGg", "g##gg##g", "G##gg##g", "ggg##ggG", "gg####gg", "Gg####gg", "gg#gg#Gg"),
    "apple": (".......w....", "......w.....", "..rr.wgg....", ".rrrrwrgr...", "rrsrrrrrrr..", "rsrrrrrrrd..", "rrrrrrrrrd..", "rrrrrrrrrd..",
              ".rrrrrrrd...", ".rrrrrrrd...", "..rrddrd...."),
    "potion": ("....WW....", "....##....", "...#ss#...", "....##....", "...#ss#...", "..#s..s#..", ".#smmmms#.", "#smmmmmms#", "#mmmmmmmm#",
               "#mmmmmmmm#", ".#mmmmmm#.", "..######.."),
}
_COLOURS = {"#": "black_concrete", "a": "cyan_concrete", "b": "light_blue_concrete", "c": "dark_prismarine", "w": "brown_concrete",
            "W": "oak_planks", "r": "red_concrete", "s": "white_concrete", "d": "red_terracotta", "g": "lime_concrete", "G": "green_concrete",
            "m": "magenta_concrete"}


@kind("giant_item")
def giant_item(b: Build) -> None:
    """A thing from the inventory, many times bigger."""
    what = b.rng.choice(list(_ITEMS))
    rows = _ITEMS[what]
    k = 2 if b.size == "large" and max(len(rows), len(rows[0])) * 2 <= 26 else 1
    thick = b.pick(1, 2, 3)
    wide, high = len(rows[0]) * k, len(rows) * k
    x0, st = -wide // 2, b.style
    b.fill(x0 - 1, 0, -2, x0 + wide, 0, thick + 1, b.aged(st.stone))
    b.fill(x0, 1, -1, x0 + wide - 1, 1, thick, B.full(st.stone))
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c != ".":
                b.fill(x0 + i * k, 2 + high - k - j * k, 0, x0 + i * k + k - 1, 2 + high - 1 - j * k, thick - 1, _COLOURS[c])
    for x in (x0 - 1, x0 + wide):
        b.lamp(x, 1, thick + 1), b.lamp(x, 1, -2)
    b.entry = (x0 + wide // 2, thick + 2)
    surroundings(b, 2, lamps=0)


@kind("garden")
def garden(b: Build) -> None:
    """Clipped hedges, paths, flowers and a small fountain."""
    st = b.style
    r = b.pick(6, 9, 13)
    leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves"
    way = st.path if B.is_full(st.path) and st.path != "dirt_path" else "gravel"
    flowers = b.rng.sample(["poppy", "dandelion", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "pink_tulip", "white_tulip"], 4)
    earth = "grass_block" if not st.hot else st.ground
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            far = math.hypot(x, z)
            cross = abs(x) <= 1 or abs(z) <= 1
            ring_ = r * .45 < far < r * .45 + 1.6
            edge = max(abs(x), abs(z)) == r
            b.set(x, 0, z, way if cross or ring_ or far < 3.4 else earth)
            if edge and not cross:
                b.set(x, 1, z, leaf), b.set(x, 2, z, leaf)
            elif not cross and not ring_ and far > 3.4 and not st.hot:
                border = r * .45 + 1.6 <= far < r * .45 + 2.6 or min(abs(x), abs(z)) == 2
                if border:
                    b.set(x, 1, z, leaf)
                elif b.chance(.75):
                    b.set(x, 1, z, flowers[(x > 0) + 2 * (z > 0)])
    q = round(r * .72)
    for x in (-q, q):                      # clipped trees in the four fields
        for z in (-q, q):
            b.set(x, 0, z, earth), b.set(x, 1, z, b.post())
            if b.chance(.5):
                for y, w in ((2, 1), (3, 1), (4, 1), (5, 0), (6, 0)):
                    b.fill(x - w, y, z - w, x + w, y, z + w, leaf) if w == 0 or y != 4 else [b.set(x + i, y, z + j, leaf) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            else:
                b.fill(x - 1, 3, z - 1, x + 1, 5, z + 1, leaf), b.set(x, 2, z, b.post())
    b.disc(0, 0, 2, 0, 0, B.full(st.stone)), b.disc(0, 0, 2, 1, 1, B.full(st.stone), inner=1.3)
    b.fill(-1, 1, -1, 1, 1, 1, liquid(b)), b.fill(0, 1, 0, 0, 2, 0, B.full(st.stone)), b.lamp(0, 3, 0)
    for x, z, f in ((3, 0, "west"), (-3, 0, "east"), (0, -3, "south")):
        if r > 6:
            b.set(x, 1, z, b.stair(st.floor, B.OPPOSITE[f]))
    for s in (-2, 2):                      # an arch over the way in
        b.fill(s, 1, r, s, 3, r, b.fence())
    b.fill(-2, 4, r, 2, 4, r, leaf), b.set(-1, 3, r, leaf), b.set(1, 3, r, leaf)
    b.entry = (0, r + 1)
    surroundings(b, 1, lamps=1)


@kind("pavilion")
def pavilion(b: Build) -> None:
    st = b.style
    r = b.pick(3, 4, 6)
    stone = B.full(st.stone)
    b.disc(0, 0, r + 1, 0, 0, stone), b.disc(0, 0, r, 1, 1, B.full(st.floor)), b.disc(0, 0, r, 1, 1, stone, inner=r - .9)
    n, h = 8, b.pick(5, 6, 7)
    for i in range(n):
        a = i * 2 * math.pi / n + math.pi / n
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 1, z, x, h, z, b.post())
    for x in range(-r - 1, r + 2):         # a rail, open in the south
        for z in range(-r - 1, r + 2):
            if r - .75 < math.hypot(x, z) <= r + .3 and b.empty(x, 2, z) and not (z > 0 and abs(x) <= 1):
                b.set(x, 2, z, b.fence())
    for i in range(r + 2):                 # a roof like a bell
        w = (r + 1.3) * (1 - i / (r + 2)) ** .8
        b.disc(0, 0, w, h + 1 + i, h + 1 + i, B.full(st.trim if i == 0 else st.roof), inner=max(-1, w - 1.5))
    b.set(0, h + r + 2, 0, B.full(st.trim)), b.set(0, h + r + 3, 0, "lightning_rod[facing=up]")
    b.set(0, h + r + 1, 0, B.full(st.trim))
    for y in range(h - 1, h + r + 1):
        b.set(0, y, 0, "chain[axis=y]")
    b.lamp(0, h - 2, 0, hanging=True)
    b.set(0, 2, 0, b.fence()), b.set(0, 3, 0, st.dye + "_carpet")
    for x, z, f in ((-1, 0, "west"), (1, 0, "east"), (0, -1, "north")):
        b.set(x, 2, z, b.stair(st.floor, f))
    b.fill(-1, 1, r + 1, 1, 1, r + 1, b.stair(st.stone, "north"))
    b.entry = (0, r + 2)
    surroundings(b, 3, trees=b.pick(0, 1, 2))


@kind("playground")
def playground(b: Build) -> None:
    w, d = b.pick((12, 9), (16, 12), (22, 16))
    st = b.style
    b.fill(0, 0, 0, w, 0, d, [("grass_block", 1)] if not st.hot else st.ground)
    b.ring(-1, -1, w + 1, d + 1, 0, 0, st.ground), b.ring(-1, -1, w + 1, d + 1, 1, 1, b.fence())
    b.set(w // 2, 1, d + 1, State(st.floor + "_fence_gate", (("facing", "south"),)))
    x, h = 1, b.pick(3, 4, 5)              # a house with a slide
    for px in (x, x + 2):
        for z in (1, 3):
            b.fill(px, 1, z, px, h + 3, z, "red_concrete")
    b.fill(x, h, 1, x + 2, h, 3, "yellow_concrete"), hip(b, x, 1, x + 2, 3, h + 4, "warped", "warped")
    for y in range(1, h + 1):
        b.set(x + 1, y, 1, "ladder[facing=south]"), b.set(x + 1, y, 0, "blue_concrete")
    for i in range(h):
        b.set(x + 1, h - i, 4 + i, "smooth_quartz_stairs[facing=north]"), b.fill(x + 1, 0, 4 + i, x + 1, h - i - 1, 4 + i, "light_blue_concrete")
        for px in (x, x + 2):
            b.set(px, h - i, 4 + i, "yellow_concrete")
    x0 = 6                                 # swings
    b.fill(x0, 1, 2, x0, 5, 2, b.fence("dark_oak")), b.fill(x0 + 5, 1, 2, x0 + 5, 5, 2, b.fence("dark_oak"))
    b.fill(x0, 6, 2, x0 + 5, 6, 2, "dark_oak_log[axis=x]")
    for px in (x0 + 1, x0 + 4):
        b.fill(px, 3, 2, px, 5, 2, "chain[axis=y]"), b.set(px, 2, 2, sign("oak_trapdoor", half="top", facing="north", open=False))
    z = d - 2                              # a sandpit
    b.fill(x0, 0, z - 2, x0 + 4, 0, z + 1, "sand"), b.ring(x0, z - 2, x0 + 4, z + 1, 1, 1, "oak_slab")
    b.fill(x0 + 1, 1, z - 1, x0 + 3, 1, z, "air"), b.set(x0 + 2, 1, z - 1, "sandstone_wall"), b.set(x0 + 3, 1, z, "sandstone")
    if b.size != "small":                  # a seesaw
        x1 = w - 3
        b.set(x1, 1, 5, "red_concrete")
        for t in range(-3, 4):
            b.set(x1, 2 if t >= 0 else 1, 5 + t, sign("birch_slab", type="bottom" if abs(t) < 2 or t < 0 else "top"), keep=t == 0) if t else b.set(x1, 2, 5, "birch_slab")
    if b.size == "large":                  # a climbing frame like a rainbow
        for i, dye in enumerate(("red", "orange", "yellow", "lime", "light_blue", "purple")):
            for k in range(25):
                a = math.pi * k / 24
                b.set(w - 8 + round(math.cos(a) * (6 - i * .9)), round(math.sin(a) * (6 - i * .9)) + 1, d - 3 , concrete(dye), keep=True)
    b.entry = (w // 2, d + 2)
    surroundings(b, 2, trees=1)


@kind("carousel")
def carousel(b: Build) -> None:
    r = b.pick(4, 6, 8)
    one, two = b.rng.choice((("red", "white"), ("light_blue", "yellow"), ("magenta", "white"), ("lime", "white")))
    b.disc(0, 0, r + 1, 0, 0, "stone_bricks"), b.disc(0, 0, r, 1, 1, "birch_planks"), b.disc(0, 0, r, 1, 1, concrete(one), inner=r - .9)
    h = b.pick(6, 7, 8)
    b.disc(0, 0, 1.3, 2, h, "quartz_block")
    for y in (3, 5):
        b.disc(0, 0, 1.3, y, y, "gold_block" if y == 3 else concrete(one), inner=.9)
    for y in range(0, r):                  # a tent of two colours
        w = (r + 1.2) * (1 - y / r)
        for x in range(-r - 2, r + 3):
            for z in range(-r - 2, r + 3):
                d = math.hypot(x, z)
                if d <= w + .2 and d > w - 2.2:
                    a = math.floor((math.atan2(z, x) / (2 * math.pi) + 1) * 8)
                    b.set(x, h + 1 + y // 2 if r > 5 else h + 1 + y, z, (one if a % 2 else two) + "_wool")
    top = h + 1 + ((r - 1) // 2 if r > 5 else r - 1)
    b.set(0, top + 1, 0, "gold_block"), b.set(0, top + 2, 0, "lightning_rod[facing=up]")
    n = b.pick(4, 6, 8)
    for i in range(n):                     # horses on poles
        a = i * 2 * math.pi / n
        x, z = round(math.cos(a) * (r - 1.6)), round(math.sin(a) * (r - 1.6))
        up = 2 + i % 2
        coat = ("white_terracotta", "brown_terracotta", "black_terracotta", "orange_terracotta")[i % 4]
        b.fill(x, 2, z, x, h, z, "chain[axis=y]")
        along = abs(math.sin(a)) > .7
        dx, dz = (1 if math.sin(a) < 0 else -1, 0) if along else (0, 1 if math.cos(a) > 0 else -1)
        b.set(x, up + 1, z, coat), b.set(x + dx, up + 2, z + dz, coat)
        b.set(x + dx, up + 1, z + dz, coat), b.set(x, up + 2, z, one + "_carpet")
    for i in range(8):
        a = i * math.pi / 4 + .39
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        b.fill(x, 2, z, x, h, z, b.fence("birch"))
        b.set(x, h, z, "glowstone")
    b.fill(-1, 1, r + 1, 1, 1, r + 1, "stone_brick_stairs[facing=north]")
    b.entry = (0, r + 2)
    surroundings(b, 2)


@kind("train")
def train(b: Build) -> None:
    """An old steam engine with its tender."""
    st = b.style
    n = b.pick(0, 1, 2)
    colour = b.rng.choice(("black_concrete", "green_concrete", "red_concrete", "blue_concrete"))
    long = 11 + n * 8
    b.fill(-long + 11 - 1, 0, -2, 12, 0, 2, "gravel")
    for x in range(-long + 10, 13):
        if x % 2 == 0:
            b.fill(x, 0, -2, x, 0, 2, "spruce_planks")
        for z in (-1, 1):
            b.set(x, 1, z, sign("rail", shape="east_west"))
    for x in range(1, 11):                 # wheels and the frame
        for z in (-1, 1):
            b.set(x, 1, z, "red_concrete" if x in (2, 5, 8) else "polished_deepslate")
        b.fill(x, 2, -1, x, 2, 1, "polished_deepslate")
    for x in range(4, 11):                 # the boiler
        for y in range(2, 6):
            for z in range(-2, 3):
                if math.hypot(y - 3.6, z) <= 1.9:
                    b.set(x, y, z, "gold_block" if x in (5, 9) and math.hypot(y - 3.6, z) > 1.3 else colour)
    b.fill(11, 3, -1, 11, 4, 1, "polished_deepslate"), b.set(11, 4, 0, "ochre_froglight[axis=y]")
    b.fill(9, 6, 0, 9, 8, 0, "polished_deepslate"), b.set(9, 9, 0, "campfire[lit=true,signal_fire=false]")
    b.fill(6, 6, 0, 6, 6, 0, "gold_block")
    for z in range(-1, 2):
        b.set(12, 1, z, "polished_blackstone_stairs[facing=west]")
    b.fill(0, 3, -2, 3, 6, 2, "air")       # the cab
    b.ring(0, -2, 3, 2, 3, 3, colour), b.fill(0, 2, -2, 3, 2, 2, "polished_deepslate")
    for x in (0, 3):
        for z in (-2, 2):
            b.fill(x, 3, z, x, 6, z, colour)
    b.fill(3, 3, -1, 3, 6, 1, colour), b.set(3, 5, -1, "glass_pane"), b.set(3, 5, 1, "glass_pane")
    b.fill(-1, 7, -2, 4, 7, 2, b.slab("dark_oak")), b.set(2, 3, 0, "furnace[facing=west,lit=true]"), b.set(0, 3, 0, "air")
    for i in range(n):                     # the tender, then a coach
        x1 = -2 - i * 8
        x0 = x1 - 6
        b.fill(x0, 2, -2, x1, 2, 2, "polished_deepslate"), b.set(x1 + 1, 2, 0, "iron_block")
        for x in (x0 + 1, x1 - 1):
            for z in (-1, 1):
                b.set(x, 1, z, "polished_deepslate")
        if i == 0:
            b.ring(x0, -2, x1, 2, 3, 4, colour), b.fill(x0 + 1, 3, -1, x1 - 1, 4, 1, "coal_block")
        else:
            b.fill(x0, 3, -2, x1, 5, 2, st.dye + "_concrete"), b.fill(x0 + 1, 3, -1, x1 - 1, 5, 1, "air")
            for x in range(x0 + 1, x1):
                if (x - x0) % 2:
                    b.set(x, 4, -2, "glass"), b.set(x, 4, 2, "glass")
                b.set(x, 3, -1, "spruce_stairs[facing=west]") if (x - x0) % 2 else None
            b.fill(x0 - 1, 6, -2, x1 + 1, 6, 2, b.slab("dark_oak")), b.fill(x1, 3, 0, x1, 4, 0, "air")
            b.fill(x1, 3, 0, x1, 4, 0, "air")
    b.entry = None
    surroundings(b, 1)


