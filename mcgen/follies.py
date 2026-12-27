"""More ornaments: things many times their size and green shapes."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .deeps import shape
from .kinds import kind
from .parts import surroundings
from .shapes import blob, line


@kind("topiary", ("plains", "forest", "birch_forest", "cherry", "jungle", "dark_forest", "lush_caves", "taiga", "savanna"))
def topiary(b: Build) -> None:
    """Hedges clipped into an elephant, a swan, a hare, a spiral or balls."""
    st = b.style
    leaf = B.leaves(st.tree[1]) if st.tree[1] in B.WOODS else "azalea_leaves"
    k = b.pick(.7, 1, 1.5)
    g = lambda *_: "flowering_azalea_leaves" if b.chance(.04) else leaf  # noqa: E731
    what = b.rng.choice(("elephant", "swan", "hare", "spiral", "balls", "giraffe", "dino"))
    S = lambda *p: tuple(v * k for v in p)  # noqa: E731
    if what == "elephant":
        shape(b, [S(0, 5, 0, 3, 3, 4), S(0, 6, 5, 2.2, 2.4, 2)], g)
        for x in (-1.8, 1.8):
            for z in (-2.4, 2.4):
                line(b, S(x, 1, z), S(x, 4, z), leaf, .8 * k)
            shape(b, [S(x * 1.6, 6.5, 4.4, 1.3, 2, .5)], g), line(b, S(x * .6, 4.6, 7), S(x * .7, 4.4, 8.6), "bone_block[axis=z]")
        line(b, S(0, 6, 7), S(0, 3, 8.5), leaf, .5 * k), line(b, S(0, 3, 8.5), S(0, 1.6, 9.2), leaf, .4 * k)
    elif what == "swan":
        shape(b, [S(0, 2.6, 0, 2.8, 2, 4.4), S(0, 9.5, 4, 1.2, 1.1, 1.6)], g)
        for i in range(12):
            a = i / 11
            line(b, S(0, 3 + 6 * a, 4 + 1.5 * math.sin(a * 5)), S(0, 3.4 + 6 * a, 4 + 1.5 * math.sin(a * 5 + .4)), leaf, .6 * k)
        b.set(0, round(9.3 * k), round(5.6 * k) + 1, "orange_concrete")
        for s in (-1, 1):
            shape(b, [S(s * 2.4, 4, -1.4, .8, 1.8, 3)], g)
    elif what == "hare":
        shape(b, [S(0, 3, 0, 2.6, 2.8, 3), S(0, 6.6, 1.6, 1.7, 1.7, 1.7), S(0, 2.6, -3.4, 1, 1, 1)], g)
        for s in (-1, 1):
            line(b, S(s * .9, 7.5, 1.4), S(s * 1.4, 12, .6), leaf, .45 * k), shape(b, [S(s * 1.7, 1.2, 2.4, .9, .9, 1.8)], g)
    elif what == "giraffe":
        shape(b, [S(0, 6, 0, 1.9, 1.8, 3), S(0, 14, 4.6, 1, 1, 1.8)], g)
        line(b, S(0, 7, 2), S(0, 14, 3.8), leaf, .7 * k)
        for x in (-1.2, 1.2):
            for z in (-2.2, 2.2):
                line(b, S(x, 1, z), S(x, 5, z), leaf, .4 * k)
            b.set(round(x * k * .5), round(15.6 * k), round(4 * k), b.fence())
    elif what == "dino":
        shape(b, [S(0, 5, 0, 2, 2.4, 3), S(0, 9, 3.4, 1.4, 1.3, 2.2)], g)
        line(b, S(0, 5, 1), S(0, 9, 3), leaf, 1.1 * k), line(b, S(0, 4.6, -2), S(0, 2, -7), leaf, .8 * k)
        for s in (-1, 1):
            line(b, S(s * 1.4, 1, .6), S(s * 1.4, 4, -.4), leaf, .7 * k), line(b, S(s * 1.4, 6, 2.4), S(s * 1.2, 5.2, 4), leaf)
    elif what == "spiral":
        h = round(15 * k)
        b.fill(0, 1, 0, 0, h, 0, b.post())
        for i in range(h * 8):
            y, a = 1 + i / 8, i * .28
            q = 3.6 * k * (1 - y / (h + 1)) + .4
            line(b, (0, y, 0), (math.cos(a) * q, y, math.sin(a) * q), leaf, 0, keep=True)
        b.set(0, h + 1, 0, leaf)
    else:
        n = b.pick(2, 3, 4)
        b.fill(0, 1, 0, 0, n * round(4 * k), 0, b.post())
        for i in range(n):
            q = 2.7 * k * (1 - i * .22)
            blob(b, 0, 2.6 * k + i * 4.2 * k, 0, q, q, q, leaf)
    x0, _, z0, x1, _, z1 = b.bounds()
    for x in range(x0 - 1, x1 + 2):        # a bed with a border
        for z in range(z0 - 1, z1 + 2):
            edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
            b.set(x, 0, z, B.full(st.base) if edge else "grass_block")
            if edge and (x, 1, z) not in b.cells:
                b.set(x, 1, z, b.slab(st.base))
            elif b.chance(.15) and (x, 1, z) not in b.cells:
                b.set(x, 1, z, b.rng.choice(("pink_tulip", "white_tulip", "oxeye_daisy", "azure_bluet")))
    b.entry = None
    surroundings(b, 2)


@kind("chessboard")
def chessboard(b: Build) -> None:
    """A board with the pieces of a game that has not been finished."""
    q = b.pick(1, 2, 3)
    light, dark = b.rng.choice((("quartz_block", "polished_blackstone"), ("smooth_quartz", "polished_deepslate"), ("birch_planks", "dark_oak_planks"), ("white_concrete", "red_concrete")))
    n = 8 * q
    b.fill(-1, 0, -1, n, 0, n, B.full(b.style.stone))
    for x in range(n):
        for z in range(n):
            b.set(x, 0, z, light if (x // q + z // q) % 2 else dark)
    back = "RNBQKBNR"
    men = {(i, 0): back[i] + "d" for i in range(8)} | {(i, 1): "Pd" for i in range(8)} | {(i, 7): back[i] + "l" for i in range(8)} | {(i, 6): "Pl" for i in range(8)}
    for _ in range(b.rng.randint(4, 14)):  # some moves
        i, j = b.rng.choice([p for p in men if men[p][0] != "K"])
        p = (i + b.rng.choice((-1, 0, 0, 1)), j + b.rng.choice((1, 2)) * (1 if men[i, j][1] == "d" else -1))
        if 0 <= p[0] < 8 and 0 <= p[1] < 8 and p not in men:
            men[p] = men.pop((i, j))
        elif b.chance(.3):
            men.pop((i, j))
    up = b.pick(1, 1.6, 2.2)
    for (i, j), man in men.items():
        c = light if man[1] == "l" else dark
        x, z = i * q + (q - 1) // 2, j * q + (q - 1) // 2
        h = round({"P": 1, "R": 2, "N": 2, "B": 3, "Q": 3, "K": 4}[man[0]] * up)
        b.fill(x, 1, z, x, h, z, c)
        if q == 3:
            for dx, _, dz in B.SIDES.values():
                b.set(x + dx, 1, z + dz, c)
        y = h + 1
        if man[0] == "R" and q > 1:
            b.fill(x, h, z, x + (q > 1), h, z + (q > 1), c), b.set(x, y, z, "stone_brick_wall")
        elif man[0] == "N":
            b.set(x, y, z, "skeleton_skull[rotation=0]" if b.chance(.1) else B.stairs("stone_bricks") + "[facing=south,half=bottom]")
        elif man[0] == "K":
            b.set(x, y, z, "gold_block"), b.set(x, y + 1, z, "end_rod[facing=up]")
        elif man[0] == "Q":
            b.set(x, y, z, "gold_block")
        elif man[0] == "B":
            b.set(x, y, z, "lightning_rod[facing=up]")
    for x in (-1, n):
        for z in (-1, n):
            b.set(x, 1, z, b.fence()), b.lamp(x, 2, z)
    b.entry = (n // 2, n + 1)
    surroundings(b, 2)


@kind("snowman", ("snowy", "taiga", "mountains"))
def snowman(b: Build) -> None:
    """A snowman taller than a house; the large one can be entered."""
    k = b.pick(.65, 1, 1.5)
    dye = b.rng.choice(("red", "blue", "green", "purple", "orange"))
    big, mid, top = 4.6 * k, 3.3 * k, 2.4 * k
    y1 = big * .85
    y2 = y1 + big * .8 + mid * .7
    y3 = y2 + mid * .8 + top * .7
    white = lambda *_: "snow_block"  # noqa: E731
    shape(b, [(0, y1, 0, big, big, big), (0, y2, 0, mid, mid, mid), (0, y3, 0, top, top, top)], white)
    zf = round(top)
    for s in (-1, 1):
        b.set(s * max(1, round(1.1 * k)), round(y3 + .8 * k), max(z for x, y, z in b.cells if x == s * max(1, round(1.1 * k)) and y == round(y3 + .8 * k)), "coal_block")
        line(b, (s * mid * .8, y2, 0), (s * (mid + 3.4 * k), y2 + 2.6 * k, 0), "dark_oak_log[axis=x]"), line(b, (s * (mid + 2 * k), y2 + 1.6 * k, 0), (s * (mid + 2.4 * k), y2 + 3.4 * k, 0), "dark_oak_log[axis=y]")
    line(b, (0, y3, zf), (0, y3, zf + 2 * k + 1), "orange_terracotta")
    for i in range(3):
        y = round(y2 - mid * .5 + i * mid * .5)
        b.set(0, y, max(z for x, yy, z in b.cells if x == 0 and yy == y), "coal_block")
    y = round(y3 - top * .75)              # scarf and hat
    b.disc(0, 0, top * .85 + .8, y, y, dye + "_wool"), b.fill(round(top * .5), y - round(2 * k), zf, round(top * .5) + (k > 1), y, zf, dye + "_wool")
    y = round(y3 + top * .72)
    b.disc(0, 0, top + 1, y, y, "black_concrete"), b.disc(0, 0, top * .75, y + 1, y + round(2.6 * k) + 1, "black_concrete"), b.disc(0, 0, top * .75, y + 1, y + 1, dye + "_concrete")
    b.disc(0, 0, big + 1, 0, 0, "snow_block")
    if b.size == "large":
        b.disc(0, 0, 4.4, 1, 4, "air"), b.fill(-1, 1, 3, 1, 2, round(big) + 1, "air"), b.fill(0, 3, 3, 0, 3, round(big) + 1, "air")
        for x in (-2, 2):
            b.chest(x, 1, -3, "south", "village/village_snowy_house")
        b.bed(0, 1, -2, "north", dye), b.set(-3, 1, 0, "crafting_table"), b.set(3, 1, 0, "furnace[facing=west,lit=false]"), b.set(0, 4, 0, "lantern[hanging=true]")
    b.entry = (0, round(big) + 2)
    surroundings(b, 2)


@kind("hourglass")
def hourglass(b: Build) -> None:
    """Sand that runs from one glass to the other."""
    r, h = b.pick(3, 4, 6), b.pick(5, 7, 11)
    frame, metal = b.rng.choice((("dark_oak_planks", "gold_block"), ("polished_blackstone", "gold_block"), ("spruce_planks", "copper_block"), ("smooth_quartz", "lapis_block")))
    sand = b.rng.choice(("yellow_terracotta", "orange_terracotta", "yellow_concrete", "amethyst_block", "soul_soil"))
    share = b.rng.uniform(.25, .75)
    b.disc(0, 0, r + 1.4, 0, 1, frame), b.disc(0, 0, r + 1.4, 1, 1, metal, inner=r + .4)
    top = 2 * h + 2
    for y in range(2, top):
        t = abs(y - (h + 1.5)) / h
        q = max(.6, r * min(1, t * 1.25) ** .6)
        b.disc(0, 0, q, y, y, "glass", inner=q - 1.05 if q > 1 else -1)
        if q > 1:
            low = y < h + 1
            level_ = (y - 1) / h if low else (y - h - 1) / h
            if level_ < (1 - share if low else share):
                b.disc(0, 0, q - 1, y, y, sand)
            else:
                b.disc(0, 0, q - 1, y, y, "air")
    b.fill(0, 2, 0, 0, h + 2, 0, sand)
    b.disc(0, 0, r + 1.4, top, top + 1, frame), b.disc(0, 0, r + 1.4, top, top, metal, inner=r + .4)
    for i in range(4):
        a = i * 1.571 + .785
        x, z = round(math.cos(a) * (r + 1)), round(math.sin(a) * (r + 1))
        b.fill(x, 1, z, x, top, z, "dark_oak_log[axis=y]" if frame != "smooth_quartz" else "quartz_pillar[axis=y]"), b.lamp(x, top + 2, z)
    b.entry = (0, r + 3)
    surroundings(b, 2)


@kind("piano")
def piano(b: Build) -> None:
    """A grand piano; some of its keys are note blocks that play."""
    n, st = b.pick(9, 15, 23), b.style
    d, y = b.pick(8, 12, 18), b.pick(3, 4, 6)
    body = b.rng.choice(("black_concrete", "polished_blackstone", "dark_oak_planks", "white_concrete", "red_terracotta"))
    b.fill(-1, 0, -1, n + 1, 0, d + 4, B.full(st.stone)), b.fill(0, 0, 0, n, 0, d + 3, b.mix(b.aged(st.accent)))
    for x in range(0, n + 1):              # the curved case
        back = d if x < n * .45 else round(d * (.45 + .55 * (.5 + .5 * math.cos((x - n * .45) / (n * .55) * math.pi))))
        z0 = d - back
        for z in range(z0, d + 1):
            edge = x in (0, n) or z == z0 or z == d
            b.set(x, y, z, body)
            b.set(x, y + 1, z, body if edge else "chain[axis=z]" if x % 2 else "gold_block"), b.set(x, y + 2, z, "air")
    for x, z in ((1, d - 1), (n - 1, d - 1), (2, 1 + (d > 9))):
        b.fill(x, 1, z, x, y - 1, z, body)
    for x in range(0, n + 1):
        b.set(x, y, d + 1, body), b.set(x, y, d + 2, body)
        note = x % 7
        b.set(x, y, d + 2, "note_block[instrument=harp,note=%d,powered=false]" % ([0, 2, 4, 5, 7, 9, 11][note] + 12 * ((x // 7) % 2)) if 0 < x < n else body)
        b.set(x, y + 1, d + 2, "air")
        b.set(x, y + 1, d + 1, "polished_blackstone_slab" if note not in (0, 3) and 0 < x < n else "quartz_slab" if 0 < x < n else body)
    b.fill(0, y - 1, d + 1, n, y - 1, d + 1, body)
    for x in range(0, n + 1):              # the lid stands open
        for t in range(b.pick(4, 6, 9)):
            if x < n * .8 or t < 3:
                b.set(x, y + 2 + t, t // 2, body, keep=True) if x < n * .45 else None
    b.fill(n // 2 - 2, 1, d + 4, n // 2 + 2, 1, d + 4, B.slab("dark_oak"))
    for x in (1, n - 1):
        b.lamp(x, y + 2, d)
    b.fill(1, 1, d + 3, n - 1, y - 1, d + 3, "air")
    if y > 3:
        for x in range(0, n + 1):
            b.fill(x, 0, d + 3, x, y - 3, d + 3, B.full(st.floor)), b.set(x, y - 3, d + 4, b.stair(st.floor, "north") if x > 0 else B.full(st.floor))
            b.set(x, 1, d + 4, "air") if y - 3 != 1 else None
    b.entry = (n // 2, d + 5)
    surroundings(b, 2)


@kind("rainbow")
def rainbow(b: Build) -> None:
    """A bow of colours between two clouds, with a pot of gold."""
    colours = ["red", "orange", "yellow", "lime", "light_blue", "blue", "purple"]
    r, thick = b.pick(9, 11, 14), b.pick(1, 1, 2)
    stuff = b.rng.choice(("_stained_glass", "_concrete", "_wool"))
    many = b.pick(5, 7, 7)
    colours = colours if many == 7 else colours[:4] + ["blue"]
    for x in range(-r - 1, r + 2):
        for y in range(1, r + 3):
            i = int(r + .5 - math.hypot(x, y - 1))
            if 0 <= i < many:
                for z in range(thick):
                    b.set(x, y, z, colours[i] + stuff)
    for s in (-1, 1):
        x = s * (r - many // 2)
        for k in range(5):
            blob(b, x + b.rng.uniform(-2, 2), 1.4, thick / 2 + b.rng.uniform(-1, 1), b.pick(1.6, 2, 2.6), 1.5, b.pick(1.4, 2, 2.6), "white_wool" if k % 2 else "snow_block" if b.style.cold else "white_concrete", keep=True)
    z = b.pick(3, 4, 5)
    x = r - many - b.pick(1, 2, 2)
    b.disc(x, z, 1, 1, 1, "black_concrete"), b.disc(x, z, 2, 2, 2, "black_concrete", inner=1.2), b.disc(x, z, 1, 2, 2, "gold_block"), b.set(x, 3, z, "raw_gold_block"), b.barrel(x, 2, z, "up", "simple_dungeon")
    b.set(x, 3, z, "air"), b.set(x + 1, 3, z, "raw_gold_block")
    b.entry = None
    surroundings(b, 2)


@kind("lantern_tree", ("plains", "forest", "birch_forest", "cherry", "jungle", "taiga", "dark_forest", "pale_garden", "swamp", "savanna", "lush_caves", "crimson_forest", "warped_forest"))
def lantern_tree(b: Build) -> None:
    """A tree hung with lanterns above benches."""
    st = b.style
    h, r = b.pick(6, 9, 13), b.pick(3.4, 5, 7.5)
    wood = st.tree[0] if st.tree[0] in B.WOODS else "oak"
    leaf = B.leaves(wood) if wood not in ("crimson", "warped") else ("nether_wart_block" if wood == "crimson" else "warped_wart_block")
    b.disc(0, 0, b.pick(.4, 1, 1.5), 0, h, b.post(wood=wood))
    for i in range(b.pick(4, 6, 8)):
        a = i * 6.283 / b.pick(4, 6, 8) + b.rng.uniform(-.2, .2)
        end = (math.cos(a) * r * .75, h + b.rng.uniform(0, 2), math.sin(a) * r * .75)
        line(b, (0, h - 2, 0), end, b.post(wood=wood)), blob(b, *end, r * .42, r * .3, r * .42, leaf, keep=True)
    blob(b, 0, h + 2, 0, r * .7, r * .42, r * .7, leaf, keep=True)
    under = [p for p, s in b.cells.items() if s.name in (leaf, B.log(wood)) and p[1] > 4 and b.empty(p[0], p[1] - 1, p[2]) and math.hypot(p[0], p[2]) > 1.8]
    b.rng.shuffle(under)
    chain = "chain[axis=y]"
    for x, y, z in under[:b.pick(8, 16, 34)]:
        low = b.rng.randint(0, max(0, min(3, y - 5)))
        for i in range(1, low + 1):
            b.set(x, y - i, z, chain)
        b.set(x, y - low - 1, z, b.rng.choice(("lantern[hanging=true]", "lantern[hanging=true]", "soul_lantern[hanging=true]")))
    q = round(r * .6)
    b.disc(0, 0, r + 1, 0, 0, st.path if st.path != "dirt_path" else "gravel", keep=True)
    for way, (dx, _, dz) in B.SIDES.items():
        for s in (-1, 0, 1):
            b.set(dx * (q + 1) + dz * s, 1, dz * (q + 1) + dx * s, b.stair(st.floor, way))
    b.entry = None
    surroundings(b, 2)


@kind("open_book")
def open_book(b: Build) -> None:
    """A book one can walk on, with a quill and an inkwell."""
    w, d = b.pick(6, 8, 10), b.pick(8, 12, 17)
    cover = b.rng.choice(("red", "blue", "green", "purple", "brown", "black")) + "_concrete"
    b.fill(-w - 1, 0, -1, w + 1, 0, d + 1, cover)
    up = lambda x: 1 + round(b.pick(1.2, 2, 3) * math.sin(min(1, abs(x) / w * 1.1) * math.pi) ** .7 * (1 if abs(x) < w else 0))  # noqa: E731
    rows = {z: b.rng.uniform(.55, .95) for z in range(d + 1)}
    for x in range(-w, w + 1):
        for z in range(0, d + 1):
            y = up(x)
            b.fill(x, 1, z, x, y, z, "smooth_quartz" if x else cover)
            ax = abs(x)
            if x and z % 2 == 0 and 1 < z < d - 1 and 1 < ax < w * rows[z]:
                b.set(x, y, z, "gray_concrete" if (x * 7 + z * 3) % 6 else "smooth_quartz")
    pic = b.rng.choice(((".r.r.", "rrrrr", "rrrrr", ".rrr.", "..r.."), ("..g..", ".ggg.", "ggggg", "..b..", "..b.."), ("y.y.y", "yyyyy", "ypypy", "yyyyy")))
    for j, row in enumerate(pic):          # a picture on the left page
        for i, c in enumerate(row):
            x, z = -w // 2 - 2 + i, 2 + j
            b.set(x, up(x), z, {"r": "red_concrete", "g": "green_concrete", "b": "brown_concrete", "y": "yellow_concrete", "p": "purple_concrete", ".": "smooth_quartz"}[c])
    b.fill(1, 0, d + 1, 1, 0, d + 2, "red_wool"), b.fill(1, 0, d + 2, 1, 0, d + 3, "red_wool")
    x = w + 3                              # the inkwell and a feather
    b.disc(x, 2, 1, 0, 1, "black_stained_glass"), b.set(x, 1, 2, "blue_concrete"), b.set(x, 0, 2, "blue_concrete")
    h = b.pick(6, 9, 13)
    for t in range(1, h):
        px, pz = x + round(t * .3), 2 - round(t * .15)
        b.set(px, 1 + t, pz, "bone_block[axis=y]" if t < h // 3 else "white_wool")
        if h // 3 < t < h - 1:
            b.set(px + 1, 1 + t, pz, "white_wool"), b.set(px - 1, 1 + t, pz, "light_gray_wool")
    b.entry = (0, d + 4)
    surroundings(b, 2)
