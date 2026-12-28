"""Ships that hang in the sky without a leg to stand on, from a squadron of fighters to a flagship as long as a city.

A ship is drawn with a ``Form`` around ``x`` 0 and ``z`` 0, its bow to the south.
The same drawing makes one that fits into a structure and one of many parts.
"""

from __future__ import annotations

import math

from . import blocks as B
from .build import LIMIT, Build
from .growth import Form
from .kinds import kind
from .parts import surroundings
from .places import LAND
from .shapes import blob, dress, line

STARS = (*LAND, "end")
LIVERIES = (
    ([("light_gray_concrete", 7), ("white_concrete", 2), ("smooth_stone", 2)], "gray_concrete", "red", "sea_lantern", "light_blue"),
    ([("white_concrete", 7), ("light_gray_concrete", 1), ("smooth_quartz", 2)], "light_gray_concrete", "blue", "sea_lantern", "light_blue"),
    ([("gray_concrete", 6), ("polished_deepslate", 2), ("light_gray_concrete", 1)], "black_concrete", "orange", "shroomlight", "orange"),
    ([("polished_blackstone", 5), ("black_concrete", 3), ("gray_concrete", 1)], "gray_concrete", "purple", "pearlescent_froglight[axis=y]", "magenta"),
    ([("white_terracotta", 6), ("bone_block[axis=y]", 2), ("smooth_quartz", 1)], "brown_terracotta", "red", "ochre_froglight[axis=y]", "yellow"),
    ([("cyan_terracotta", 6), ("light_gray_concrete", 2), ("gray_concrete", 1)], "gray_concrete", "lime", "verdant_froglight[axis=y]", "lime"),
)
FLESH = (
    ([("purple_terracotta", 5), ("purple_wool", 2), ("magenta_terracotta", 2)], "bone_block[axis=y]", "magenta", "pearlescent_froglight[axis=y]", "magenta"),
    ([("warped_wart_block", 5), ("cyan_terracotta", 3), ("dark_prismarine", 1)], "prismarine", "cyan", "verdant_froglight[axis=y]", "lime"),
    ([("nether_wart_block", 5), ("red_terracotta", 3), ("crimson_hyphae[axis=y]", 1)], "bone_block[axis=y]", "red", "shroomlight", "orange"),
)


class Ship(Form):
    """A form with the colours of its fleet; ``y0`` is the level of its axis, ``gap`` the free blocks below it."""

    def __init__(self, b: Build, k: float, livery: tuple, gap: int, open_: bool = True):
        super().__init__(b)
        self.k, self.gap, self.open = k, gap, open_
        self.hull, self.dark, self.dye, self.glow, self.beam = livery
        self.mark, self.glass = self.dye + "_concrete", self.beam + "_stained_glass"
        self.hatch = None

    def over(self, deep: float) -> float:
        """The axis of a ship that reaches so far down."""
        return self.gap / self.k + deep

    def along(self, z0: float, z1: float, shape, power: float = 4, x: float = 0, cut: bool = False) -> None:
        """A hull along ``z``; ``shape(t)`` from the stern (0) to the bow (1) gives half its width, its top, its bottom."""
        k, a, c = self.k, self.n(z0), self.n(z1)
        cells = []
        for z in range(a, c + 1):
            w, top, low = shape((z - a) / max(1, c - a))
            w, mid, h = w * k + .3, (top + low) / 2 * k, (top - low) / 2 * k + .3
            for i in range(math.ceil(x * k - w), math.floor(x * k + w) + 1):
                for y in range(math.ceil(mid - h), math.floor(mid + h) + 1):
                    if (abs(i - x * k) / w) ** power + (abs(y - mid) / h) ** power <= 1.001:
                        cells.append((i, y, z))
        self._put(cells, cut)

    def decks(self, skin, z: float = 0, x: float = 0) -> None:
        """Makes the hull hollow, with a deck every five blocks and a way up in a beam of light."""
        x, z = self.n(x), self.n(z)
        column = sorted(y for i, y, j in self.body if i == x and j == z)
        low = column[0]
        top = next((y for y in column if (x, y + 1, z) not in self.body), low)
        levels = [low] + [y for y in range(low + 5, top - 3, 5)]
        k = self.k
        self.raise_(skin, [y / k for y in levels], self.dark, (x / k, z / k))
        for (i, y, j) in sorted(self.hollow):                  # lamps in the ceilings
            if i % 7 == 0 and j % 7 == 0 and (i, y + 1, j) not in self.hollow and y - 2 >= low:
                self.b.set(i, y + 1, j, self.glow)
        if self.open:
            self.hatch = (x, low, z)

    def ray(self) -> None:
        """The beam that lifts guests aboard: a ladder in a shaft of light."""
        if not self.hatch:
            return
        b, (x, low, z) = self.b, self.hatch
        for y in range(1, low + 1):
            for i, j in ((x, z - 1), (x - 1, z), (x + 1, z)):
                b.set(i, y, j, self.glow if y == low else self.glass) if y == low or (i, y, j) not in self.hollow else None
            b.set(x, y, z, "ladder[facing=south]")
        if len(self.levels) < 2:
            b.fill(x, low + 1, z, x, low + 2, z, "air")

    def lit(self, share: float = .5, every: int = 3) -> None:
        """Rows of small windows at the height of the eyes on every deck."""
        glass = self.beam + "_stained_glass"
        for x, y, z in sorted(self.shell):
            if any(y == lv + 2 for lv in self.levels) and z % every and (z // every) % 3 != 1 and ((x - 1, y, z) in self.hollow or (x + 1, y, z) in self.hollow) and (z * 7 + y) % 10 < share * 10:
                self.b.set(x, y, z, glass)

    def engine(self, x: float, y: float, z: float, r: float, tail: float = 2.4, twin: bool = False) -> None:
        """A nozzle at the stern with its flame."""
        k = self.k
        for s in (1, -1) if twin else (1,):
            for j in range(self.n(z - tail), self.n(z + 1.6) + 1):
                t = (self.n(z) - j) / max(1, tail * k)
                q = r * k if t <= 0 else r * k * (1 - t) * .8
                for i in range(math.floor(s * x * k - q), math.ceil(s * x * k + q) + 1):
                    for v in range(math.floor(y * k - q), math.ceil(y * k + q) + 1):
                        d = math.hypot(i - s * x * k, v - y * k)
                        if d <= q + .3:
                            self.b.set(i, v, j, self.glass if t > .05 else self.glow if t >= 0 and d < max(.6, q - .6) else self.dark, keep=t < 0)

    def gun(self, x: float, y: float, z: float, r: float = 1, long: float = 3, ahead: int = 1, twin: bool = True) -> None:
        """A turret; ``y`` is the deck on which it stands."""
        b, k = self.b, self.k
        for s in (1, -1) if twin and x else (1,):
            blob(b, s * x * k, y * k, z * k, max(1, r * k), max(1, r * k), max(1, r * k), self.dark)
            for i in ({-1, 1} if r * k > 1.4 else {0}):
                g = round(i * r * k * .5)
                b.fill(self.n(s * x) + g, self.n(y + r * .5), self.n(z), self.n(s * x) + g, self.n(y + r * .5), self.n(z + ahead * long), "polished_deepslate")

    def block(self, x0, y0, z0, x1, y1, z1, block, keep: bool = False) -> None:
        self.b.fill(*(self.n(v) for v in (x0, y0, z0, x1, y1, z1)), block, keep)

    def ray_gun(self, p, q, block: str) -> None:
        line(self.b, [v * self.k for v in p], [v * self.k for v in q], block, 0, True)


def fighter(b: Build, x: int, y: int, z: int, f: Ship, look: str, ahead: int = 1) -> None:
    """A fighter eight blocks long; its size never changes."""
    hull, d = f.hull[0][0], ahead
    put = lambda i, j, k, s: b.set(x + i, y + j, z + d * k, s)  # noqa: E731
    for k in range(-2, 4):
        put(0, 0, k, hull if k < 3 else f.mark)
    put(0, 1, 0, f.glass), put(0, 1, -1, hull), put(0, 0, -3, f.glow), put(0, 0, -4, f.glass)
    for s in (-1, 1):
        if look == "cross":
            for up in (-1, 1):
                for i in (1, 2, 3):
                    put(s * i, up * ((i + 1) // 2), -1, hull), put(s * i, up * ((i + 1) // 2), -2, hull if i < 3 else f.mark)
                for k in range(0, 3):
                    put(s * 3, up * 2, k, f.mark if k < 1 else "polished_deepslate")
        elif look == "panel":
            put(s, 0, 0, hull), put(s * 2, 0, 0, hull)
            for j in range(-2, 3):
                for k in range(-2, 3):
                    if abs(j) + abs(k) < 4:
                        put(s * 3, j, k, f.dark if j and k else f.mark)
        else:
            for i in (1, 2, 3):
                for k in range(-2, 2 - i):
                    put(s * i, 0, k, hull if i < 3 else f.mark)
            put(s * 3, 1, -2, f.mark), put(s, 0, -3, f.glow)


LOOKS = ("cross", "panel", "dart")


# ---------------------------------------------------------------------------
# the ships
# ---------------------------------------------------------------------------
def wedge(f: Ship) -> None:
    """A blade of steel with a tower at its stern."""
    b, y = f.b, f.over(2.4)
    f.along(-13, 14, lambda t: ((1 - t) * 9.6 + .3, y + (1 - t) * 3 + .2, y - (1 - t) * 2.4 - .1), 1.25)
    f.along(-12, 3, lambda t: ((1 - t) * 5 + .5, y + 5 - t * 3, y), 3)
    edge = f.n(y)
    skin = lambda i, j, k: f.mark if j == edge and k % 9 > 5 else f.glow if j == edge and k % 3 == 0 else b.mix(f.hull)  # noqa: E731
    f.decks(skin, -3)
    f.lit(.4)
    f.block(-1.4, y + 4.6, -11, 1.4, y + 7, -8, f.hull), f.block(-4, y + 7, -11, 4, y + 9, -8.6, f.hull), f.block(-3.4, y + 8, -8.6, 3.4, y + 8, -8.6, f.glass)
    for s in (-1, 1):
        f.orb(s * 3, y + 10, -10, .9, f.mark), f.engine(s * 5, y, -13, 1.2)
    f.engine(0, y + .4, -13, 1.6, 3)
    for z in (-6, -2):
        f.gun(5 - (z + 6) * .3, y + 1.6 - (z + 6) * .1, z, .7, 2.4)


def battleship(f: Ship) -> None:
    """A long hull with a hammer for a bow, and rows of turrets."""
    b, y = f.b, f.over(3.4)
    wide = lambda t: 4.4 if t < .3 else 4.4 - (t - .3) * 6 if t < .5 else 3.2 if t < .74 else 3.2 + (t - .74) * 14 if t < .82 else 4.4 - (t - .82) * 7  # noqa: E731
    f.along(-13, 14, lambda t: (wide(t), y + (3 if t < .3 else 2.2 if t < .78 else 2.6 - (t - .78) * 4), y - (3.2 if t < .3 else 2.2 if t < .8 else 2.4 - (t - .8) * 5)), 6)
    stripe = f.n(y)
    f.decks(lambda i, j, k: f.mark if j == stripe and abs(i) > 1 else f.dark if k % 8 == 0 else b.mix(f.hull), -3)
    f.lit()
    f.block(-2, y + 3, -11, 2, y + 5, -5, f.hull), f.block(-1.4, y + 5, -10, 1.4, y + 7, -7, f.hull), f.block(-1.4, y + 6, -7, 1.4, y + 6, -7, f.glass), f.block(-3, y + 7, -9.6, 3, y + 7, -9, f.dark)
    f.block(0, y + 7, -8, 0, y + 9.4, -8, "iron_bars")
    for x, v in ((2.4, 1.5), (2.4, -1.6)):
        f.engine(x, y + v, -13, 1.3, 2.6, twin=True)
    for z in (-2.4, 2, 6):
        f.gun(0, y + 2.6, z, 1, 3.2)
    for z in (-9, -5, 9):
        f.gun(4.6, y + .4, z, .7, 2.6)
    for s in (-1, 1):                      # fins with the colours
        for i in range(f.n(3) + 1):
            f.b.fill(s * (f.n(4.4) + i), f.n(y - 1), f.n(-12) + i // 2, s * (f.n(4.4) + i), f.n(y - 1), f.n(-8) - i // 2, f.mark if i == f.n(3) else f.dark)


def carrier(f: Ship) -> None:
    """A flying deck, open from bow to stern, from which the fighters start."""
    b, y = f.b, f.over(3)
    f.along(-13, 13, lambda t: (6.4 if t < .8 else 6.4 - (t - .8) * 9, y + 3, y - 3 + max(0, t - .6) * 6), 7)
    deck = f.n(y + 3)
    f.decks(lambda i, j, k: (f.glow if k % 6 == 0 and abs(i) == f.n(1.4) else "white_concrete" if i == 0 and k % 5 < 3 else "gray_concrete") if j == deck else f.mark if j == f.n(y + 1.6) else b.mix(f.hull), -4)
    f.lit()
    lo, hi, w = f.levels[0] + 1, min(deck - 1, f.levels[0] + max(4, f.n(4))), f.n(3.6)
    for k in range(f.n(4), f.n(14) + 1):   # the mouth of the hangar
        for i in range(-w, w + 1):
            for j in range(lo, hi + 1):
                if (i, j, k) in f.shell or (i, j, k) in f.hollow:
                    b.set(i, j, k, "air")
    for i in (-w - 1, w + 1):
        for j in range(lo, hi + 1):
            for k in range(f.n(11), f.n(9), -1):
                if (i, j, k) in f.shell:
                    b.set(i, j, k, f.glow)
                    break
    f.block(3.4, y + 3.4, -8, 5.4, y + 6, -3, f.hull), f.block(2.6, y + 6, -7.4, 6, y + 7.4, -4, f.hull), f.block(2.6, y + 7, -4, 6, y + 7, -4, f.glass), f.block(4.4, y + 8, -6, 4.4, y + 10, -6, "iron_bars"), f.block(3.4, y + 8.4, -6, 5.4, y + 8.4, -6, f.mark)
    for x in (2, 5):
        f.engine(x, y, -13, 1.2, 2.6, twin=True)
    f.gun(6.4, y - .6, 5, .7, 2.6), f.gun(6.4, y - .6, -9, .7, 2.6)
    look = b.rng.choice(LOOKS)
    for i in range(b.pick(1, 2, 3) if f.k < 1.3 else round(f.k * 3)):      # some wait on the deck
        x, z = -f.n(3.6), f.n(9) - 9 * i
        if z > f.n(-11):
            fighter(b, x, deck + 3, z, f, look)
            b.fill(x, deck + 1, z, x, deck + 2, z, "iron_block")


def ring_ship(f: Ship) -> None:
    """An ark: a turning ring where people live, around a long spine."""
    b, y = f.b, f.over(10.4)
    f.along(-13, 13, lambda t: ((r := 2.6 if t < .24 else 1.7 if t < .8 else 3 - (t - .8) * 9), y + r, y - r), 2.2)
    m = 40
    for i in range(m):
        a = i * 6.2832 / m
        f.ball(math.cos(a) * 9, y + math.sin(a) * 9, 0, 1.4, 1.4, 2)
    for i in range(4):
        a = i * 1.5708 + .7854
        f.limb([(math.cos(a) * 1, y + math.sin(a) * 1, 0), (math.cos(a) * 9, y + math.sin(a) * 9, 0)], .3)
    f.limb([(0, y - 9, 0), (0, y, 0)], 1.2)
    green = [("moss_block", 3), ("grass_block", 1)]
    f.decks(lambda i, j, k: f.mark if math.hypot(i, j - y * f.k) < 4 * f.k and k % 7 == 0 else f.glass if 0 < abs(k) < f.n(1.3) and math.hypot(i, j - y * f.k) < 8.2 * f.k and math.hypot(i, j - y * f.k) > 7 * f.k and i % 4 else b.mix(f.hull), 0)
    for i, j, k in sorted(f.hollow):       # gardens at the foot of the ring
        if j > f.n(y - 10.4) and (i, j - 1, k) in f.shell and abs(i) > 3 and j < f.n(y - 6) and b.chance(.7):
            b.set(i, j - 1, k, b.mix(green))
    f.lit(.7)
    for i in range(m):                     # lights around
        a = i * 6.2832 / m
        if i % 4 == 0:
            f.b.set(f.n(math.cos(a) * 10.5), f.n(y + math.sin(a) * 10.5), 0, f.glow)
    f.engine(0, y, -13, 2.2, 3), f.orb(0, y, 13, .8, f.glow)
    for s in (-1, 1):                      # sails for the light of the sun
        f.block(s * 2, y, -8, s * 9, y, -5, "blue_stained_glass"), f.block(s * 2, y, -6.6, s * 9, y, -6.4, "iron_block")


def explorer(f: Ship) -> None:
    """A saucer in front, two engines on struts behind."""
    b, y = f.b, f.over(4.4)
    f.ball(0, y + 1.6, 5, 9, 1.9, 9), f.ball(0, y + 3, 5, 3.6, 1.6, 3.6)
    f.limb([(0, y - 2, -4), (0, y + .4, -1), (0, y + 1.4, 2)], 1.7)
    f.along(-10, 3, lambda t: ((r := 2 + math.sin(t * 2.6) * .6), y - 2 + r, y - 2 - r), 2)
    f.decks(lambda i, j, k: f.mark if j == f.n(y + 1.6) and (abs(round(math.atan2(k - 5 * f.k, i) * 8)) % 5 == 0) else f.glass if j > f.n(y + 3.8) else b.mix(f.hull), 4, -2.4)
    f.lit(.8, 2)
    for s in (-1, 1):
        for t in range(0, 11):
            q = t / 10
            f.block(s * (1.4 + 5.2 * q), y - 1 + 5 * q, -7 - q, s * (1.4 + 5.2 * q), y - 1 + 5 * q, -4.6 - q, f.hull)
        for j in range(f.n(-13), f.n(0) + 1):
            blob(b, s * 6.8 * f.k, (y + 4.4) * f.k, j, max(1, 1.2 * f.k), max(1, 1.2 * f.k), .5, f.hull[0][0] if (j - f.n(-13)) % 5 else f.mark)
        f.block(s * 6.8, y + 4.4 + 1.2, -11, s * 6.8, y + 4.4 + 1.2, -2, f.glass), f.orb(s * 6.8, y + 4.4, 0, 1.2, f.glow), f.engine(s * 6.8, y + 4.4, -13, .9, 2)
    f.orb(0, y - 2, 3.4, 1.3, "orange_stained_glass", f.glow), f.orb(0, y - .4, 5, .7, f.glow)


def battle_moon(f: Ship) -> None:
    """A station as round as a moon, with a trench around it and one great eye."""
    b, r = f.b, 10
    y = f.over(r)
    f.ball(0, y, 0, r)
    ex, ey, ez = 3.6, y + 4.6, 8.2
    f.ball(ex * 1.22, y + 4.6 * 1.22, ez * 1.22, 4.2, cut=True)
    for x, j, z in list(f.body):
        if j == f.n(y) and math.hypot(x, z) > (r - 1) * f.k:
            f.body.discard((x, j, z))
    f.decks(lambda i, j, k: f.dark if (i * 3 + j * 5) % 11 < 2 or j % max(4, f.n(4)) == 0 and k % 3 else b.mix(f.hull), 0)
    for i, j, k in sorted(f.shell):
        d = math.hypot(i / f.k - ex * 1.22, j / f.k - y - 4.6 * 1.22, k / f.k - ez * 1.22)
        if d < 4.2 + 1.6 / f.k + .2:
            b.set(i, j, k, f.dark if d < 4.6 else f.mark) if d < 5.2 else None
        elif abs(j - f.n(y)) == 1 and k % 3 == 0:
            b.set(i, j, k, f.glow)
        elif b.chance(.012):
            b.set(i, j, k, f.glow)
    aim = (ex * 1.9, y + 4.6 * 1.65, ez * 1.55)
    for a in range(6):                     # rays that meet before the eye
        t = a * 1.0472
        p = (ex + 2.6 * math.cos(t), ey + 2.6 * math.sin(t), ez + .6 - 1.4 * math.sin(t))
        f.ray_gun(p, aim, "lime_stained_glass")
    f.orb(*aim, .7, "verdant_froglight[axis=y]")


def bio_ship(f: Ship) -> None:
    """It was not built but hatched, and it swims between the stars."""
    b, y = f.b, f.over(4.4)
    sway = lambda t: math.sin(t * 3.4) * 1.2  # noqa: E731
    for i in range(30):
        t = i / 29
        r = (5 * math.sin(min(1, t * 1.15 + .12) * 2.75) ** .8 + .5) if t < .98 else 1
        f.ball(0, y + sway(t), -12 + t * 24, max(1, r), max(1, r * .8), 1.6)
    f.decks(lambda i, j, k: b.mix(f.hull), 0)
    f.spots(.04, f.glow), f.lit(.3, 2)
    for i in range(6):                     # ribs along the back
        z = -8 + i * 3
        t = (z + 12) / 24
        h = 5 * math.sin(min(1, t * 1.15 + .12) * 2.75) ** .8 * .8
        f.vein([(0, y + sway(t) + h - .4, z), (0, y + sway(t) + h + 2, z - 1), (0, y + sway(t) + h + 3 - abs(i - 3) * .4, z - 3)], f.dark, .5, .2)
    for s in (-1, 1):                      # fins and feelers
        for q in range(9):
            f.vein([(s * 3, y, 1 - q * .7), (s * 7, y + 1.4, -1 - q * .8), (s * (11 - q * .5), y - 1, -4 - q)], f.dye + "_stained_glass" if q % 3 else f.dark, 0)
        f.vein([(s * 1.6, y - 1, 11), (s * 3, y - 3.6, 13), (s * 1.2, y - 4.2, 14.6)], f.dark, .6, .2)
        f.orb(s * 3, y + 1.6, 9, 1.1, f.glow, "black_concrete"), b.set(f.n(s * 3.6), f.n(y + 1.7), f.n(9.9), "black_concrete")
        f.vein([(s * 1, y, -11), (s * 3, y + 1.6, -13), (s * 2, y - 1.4, -15)], f.hull, .6, .2)


def squadron(f: Ship) -> None:
    """Five or more fighters that fly in a wedge."""
    b, look = f.b, f.b.rng.choice(LOOKS)
    y = f.gap + 3
    many = b.pick(3, 5, 7)
    for i in range(many):
        row, s = (i + 1) // 2, 1 if i % 2 else -1
        fighter(b, s * row * 4, y + row * 4 + (1 if s > 0 else 0), 10 - row * 7, f, look)


def skirmish(f: Ship) -> None:
    """Two sides that shoot at each other, and something that has just burst."""
    b, y = f.b, f.gap
    other = Ship(b, f.k, b.rng.choice([v for v in LIVERIES if v[2] != f.dye]), f.gap)
    a, c = b.rng.sample(LOOKS, 2)
    spots = [(-8, 4, -9), (7, 9, -10), (-2, 15, -10), (9, 2, -7)][:b.pick(2, 3, 4)]
    for i, (x, h, z) in enumerate(spots):
        x, z, h = round(x * .9), round(z * f.k), round(h * f.k)
        fighter(b, x, y + h + 2, z, f, a), fighter(b, -x, y + h + 3 - i, -z, other, c, -1)
        line(b, (x, y + h + 2, z + 5), (x // 3, y + h + 2, -z // 2), "red_stained_glass", 0, True)
        line(b, (-x, y + h + 3 - i, -z - 5), (-x // 2, y + h + 4, 1), "lime_stained_glass", 0, True)
    x, h, r = b.rng.randint(-2, 2), y + round(9 * f.k), b.pick(2, 3, 4)
    blob(b, x, h, 0, r + 1, r + 1, r + 1, [("orange_stained_glass", 4), ("yellow_stained_glass", 2), ("red_stained_glass", 1), ("air", 3)])
    blob(b, x, h, 0, r - .6, r - .6, r - .6, [("shroomlight", 2), ("yellow_concrete", 2), ("orange_concrete", 1)])
    for _ in range(14):
        p = [b.rng.uniform(-1, 1) for _ in range(3)]
        b.set(x + round(p[0] * r * 2.2), h + round(p[1] * r * 2), round(p[2] * r * 2.2), b.mix([(f.dark, 1), (other.mark, 1), ("orange_stained_glass", 1)]), keep=True)


SHIPS = {"star_cruiser": wedge, "star_battleship": battleship, "star_carrier": carrier, "ring_ship": ring_ship, "star_explorer": explorer, "battle_moon": battle_moon, "bio_ship": bio_ship,
         "fighter_squadron": squadron, "space_battle": skirmish}
HIGH = {"ring_ship": 21, "battle_moon": 22, "star_cruiser": 13, "star_battleship": 13, "star_carrier": 14, "star_explorer": 13, "bio_ship": 14}


def livery(b: Build, key: str) -> tuple:
    return b.rng.choice(FLESH if key == "bio_ship" else LIVERIES)


def clothes(b: Build, f: Ship) -> None:
    """What the furniture aboard is made of."""
    dress(b, floor="birch", post="birch", glass=f.glass, dye=f.dye, dye2="gray", base="smooth_stone", stone="stone_bricks", roof="stone_bricks", trim="smooth_quartz", accent="smooth_quartz", light="end_rod")


def launch(b: Build, key: str, k: float, colours: tuple, gap: int, guests: bool = True) -> Ship:
    """Draws a ship over the ground; with ``guests`` there is a way in and all that a crew needs."""
    from . import interiors
    f = Ship(b, k, colours, gap, guests)
    SHIPS[key](f)
    f.ray()
    if f.hatch:
        before, b.style = b.style, b.style
        clothes(b, f)
        B.join(b.cells)
        interiors.enrich(b, "living" if key == "bio_ship" else "future", False)
        x, low, z = f.hatch
        spots = [(i, j, h) for i, j, h in sorted(f.hollow) if j == low + 1 and b.empty(i, j, h) and b.empty(i, j + 1, h) and max(abs(i - x), abs(h - z)) > 1 and B.is_full(b.get(i, j - 1, h).name)]
        if spots:
            b.chest(*b.rng.choice(spots), "south", "end_city_treasure")
        b.style = before
    return f


def _single(key: str):
    def build(b: Build) -> None:
        colours, gap = livery(b, key), b.pick(5, 7, 7)
        state, size = b.rng.getstate(), b.pick(.74, 1, 1.12)
        for i in range(14):
            b.rng.setstate(state)
            launch(b, key, size * (1 - .035 * i), colours, gap)
            x0, _, z0, x1, y1, z1 = b.bounds()
            if x1 - x0 < LIMIT and z1 - z0 < LIMIT and y1 < LIMIT - 1:
                break
            b.cells, b.data, b.entities = {}, {}, []
        else:
            raise ValueError(f"{key} does not fit")
        b.entry = None
        surroundings(b, 2, lamps=0)
        for x in range(x0, x1 + 1):        # the ground reaches as far as the ship
            for z in range(z0, z1 + 1):
                b.set(x, 0, z, b.style.ground, keep=True)
    build.__doc__ = SHIPS[key].__doc__
    return build


for _key in SHIPS:
    kind(_key, STARS)(_single(_key))


# ---------------------------------------------------------------------------
# fleets of many parts
# ---------------------------------------------------------------------------
FLEETS = {                                 # the flagship, what goes with it, whom they meet
    "star_armada": ("star_cruiser", ("star_battleship", "star_cruiser", "fighter_squadron", "star_carrier")),
    "carrier_fleet": ("star_carrier", ("fighter_squadron", "fighter_squadron", "star_battleship", "star_explorer")),
    "explorer_fleet": ("star_explorer", ("star_explorer", "ring_ship", "fighter_squadron")),
    "ark_fleet": ("ring_ship", ("star_battleship", "ring_ship", "star_carrier", "fighter_squadron")),
    "moon_station": ("battle_moon", ("star_cruiser", "fighter_squadron", "star_cruiser", "fighter_squadron")),
    "bio_fleet": ("bio_ship", ("bio_ship",)),
    "great_battle": ("star_battleship", ("fighter_squadron", "star_battleship", "star_cruiser", "bio_ship", "fighter_squadron")),
    "ship_graveyard": ("star_battleship", ("star_cruiser", "star_explorer", "star_battleship", "star_carrier")),
}


def stamp(b: Build, s: Build, x0: int, y0: int, z0: int, back: bool = False) -> None:
    """Puts what was drawn elsewhere into the fleet, perhaps with its bow to the north."""
    d = -1 if back else 1
    for (x, y, z), state in s.cells.items():
        if back:
            if "facing" in dict(state.props) and state.get("facing") in B.SIDES:
                state = state.with_(facing=B.OPPOSITE[state.get("facing")])
            if any(w in dict(state.props) for w in B.SIDES):   # panes and bars are joined anew
                state = B.State(state.name)
        b.cells[x0 + d * x, y0 + y, z0 + d * z] = state
    for (x, y, z), tags in s.data.items():
        b.data[x0 + d * x, y0 + y, z0 + d * z] = tags


def wreck(s: Build, f: Ship) -> None:
    """Tears a ship apart: great holes, burnt edges and pieces that drift."""
    x0, y0, z0, x1, y1, z1 = s.bounds()
    rng = s.rng
    for i in range(3 + round(f.k)):
        c = (rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0 * .8, z1 * .8)) if i else ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) * .5 + (z1 - z0) * .16)
        r = (x1 - x0) * (.5 if not i else rng.uniform(.14, .3))
        for p in list(s.cells):
            d = math.dist((p[0], p[1], p[2] * (1.8 if not i else 1)), (c[0], c[1], c[2] * (1.8 if not i else 1))) + rng.uniform(-1, 1)
            if d < r:
                s.drop(*p)
            elif d < r + 1.6 and B.is_full(s.cells[p].name):
                s.cells[p] = B.State(rng.choice(("black_concrete", "coal_block", "blackstone", "magma_block")))
        for _ in range(round(r * 2)):
            p = tuple(round(c[q] + rng.uniform(-r, r)) for q in range(3))
            if p[1] > 1:
                blob(s, *p, rng.choice((.5, 1, 1.4)), .6, rng.choice((.5, 1)), rng.choice((f.dark, f.mark, f.hull[0][0], "iron_bars")))
    glow = {f.glow.split("[")[0]}
    for p, state in list(s.cells.items()):                     # hardly a light burns there
        if state.name in glow and rng.random() < .8:
            s.cells[p] = B.State("gray_concrete")


def gather(city) -> None:
    """A whole fleet in the sky; the flagship is as long as the city would be wide."""
    b, rng, whole, key = city.b, city.rng, city.whole, city.key
    flag, more = FLEETS[key]
    battle, dead = key == "great_battle", key == "ship_graveyard"
    fresh = lambda: Build(b.style, rng, city.c.size, city.c.loot == "yes")  # noqa: E731
    ours = livery(b, flag)
    foes = livery(b, "bio_ship") if battle else ours
    mid = whole // 2
    k = min(whole / 34, 42 / HIGH[flag]) * (.72 if battle else 1)
    s = fresh()
    f = launch(s, flag, k, ours, 12, not dead)
    if dead:
        wreck(s, f)
    side = round(whole * .2) if battle else 0
    x, _, z = f.hatch or (0, 0, 0)
    stamp(b, s, mid - side, 0, mid)
    taken = []
    box = lambda q, a, c, e, back: ((a - q[3], c + q[1], e - q[5], a - q[0], c + q[4], e - q[2]) if back else (a + q[0], c + q[1], e + q[2], a + q[3], c + q[4], e + q[5]))  # noqa: E731
    clash = lambda p, q: all(p[i] - 2 <= q[i + 3] and q[i] - 2 <= p[i + 3] for i in range(3))  # noqa: E731
    solid = {(p[0] // 4, p[1] // 4, p[2] // 4) for p in b.cells}
    guns = []
    if battle:                             # the other flagship comes the other way
        s = fresh()
        launch(s, "bio_ship", k * .95, foes, 14, False)
        stamp(b, s, mid + side + round(whole * .06), 0, mid, True)
        solid |= {(p[0] // 4, p[1] // 4, p[2] // 4) for p in b.cells}
    want, tries = city.n * city.n + 2, 0
    while want and tries < 70:
        tries += 1
        name = more[tries % len(more)]
        back = battle and tries % 2 == 0 or battle and name == "bio_ship"
        s = fresh()
        f = launch(s, name, rng.uniform(.5, .95) if name in ("fighter_squadron", "bio_ship") else rng.uniform(.55, .85) * (1 + city.n * .08), foes if back else ours, 2, False)
        if dead:
            wreck(s, f)
        q = s.bounds()
        w, d, h = q[3] - q[0], q[5] - q[2], q[4] - q[1]
        for _ in range(24):
            x = rng.randint(w // 2 + 2, whole - w // 2 - 3) - (q[0] + q[3]) // 2 * (-1 if back else 1)
            z = rng.randint(d // 2 + 2, whole - d // 2 - 3) - (q[2] + q[5]) // 2 * (-1 if back else 1)
            y = rng.randint(6, max(7, 52 - h))
            p = box(q, x, y, z, back)
            if min(p[0], p[2]) < 0 or max(p[3], p[5]) >= whole or any(clash(p, o) for o in taken):
                continue
            if abs(x - mid) < w // 2 + 5 and abs(z - mid - 6) < d // 2 + 12 and p[1] < 14:
                continue                   # below the flagship is the way in
            if any((i, j, e) in solid for i in range((p[0] - 1) // 4, (p[3] + 1) // 4 + 1) for j in range((p[1] - 1) // 4, (p[4] + 1) // 4 + 1) for e in range((p[2] - 1) // 4, (p[5] + 1) // 4 + 1)):
                continue
            stamp(b, s, x, y, z, back), taken.append(p), guns.append((back, ((p[0] + p[3]) // 2, (p[1] + p[4]) // 2, p[2] if back else p[5])))
            want -= 1
            break
    if battle:                             # rays from side to side, and fire where they hit
        us, them = [g for who, g in guns if not who] or [(mid - side, 24, mid + 10)], [g for who, g in guns if who] or [(mid + side, 24, mid - 10)]
        for i in range(8 + city.n * 5):
            a, c = rng.choice(us), rng.choice(them)
            ray, t = "lime_stained_glass" if i % 2 else "red_stained_glass", rng.uniform(.1, .6)
            if i % 2:
                a, c = c, a
            at = lambda v: tuple(max(1, min(whole - 1, round(a[q] + (c[q] - a[q]) * v))) for q in range(3))  # noqa: E731, B023
            line(b, at(t), at(t + .25), ray, 0, True)
        for _ in range(3 + city.n):
            x, y, z, r = rng.randint(8, whole - 9), rng.randint(16, 46), rng.randint(8, whole - 9), rng.uniform(1.5, 4)
            blob(b, x, y, z, r, r, r, [("orange_stained_glass", 4), ("yellow_stained_glass", 2), ("shroomlight", 2), ("red_stained_glass", 1)], True)
