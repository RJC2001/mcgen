"""Bodies that no mason would build: bulbs, limbs and twisted spires that are hollow and can be lived in.

A ``Form`` collects cells; ``raise_`` turns them into a shell with floors inside.
Every measure is that of the medium size, ``y`` 0 is the ground.
"""

from __future__ import annotations

import math

from . import blocks as B
from .build import LIMIT, Build
from .kinds import kind
from .shapes import blob, line, sign

SIX = tuple(B.FACES.values())


def curve(points, n: int = 8) -> list[tuple]:
    """Points along a smooth way through the given ones."""
    p = [points[0], *points, points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, q, r, d = p[i - 1:i + 3]
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * q[k] + (r[k] - a[k]) * t + (2 * a[k] - 5 * q[k] + 4 * r[k] - d[k]) * t * t + (3 * q[k] - a[k] - 3 * r[k] + d[k]) * t ** 3) for k in range(3)))
    return [*out, tuple(points[-1])]


class Form:
    def __init__(self, b: Build, small: float = .75, medium: float = 1, large: float = 1.35):
        self.b, self.k = b, b.pick(small, medium, large) * getattr(b, "shrink", 1)
        self.body: set[tuple] = set()
        self.shell: set[tuple] = set()
        self.hollow: set[tuple] = set()
        self.levels: list[int] = []

    def n(self, v: float) -> int:
        return round(v * self.k)

    # -- cells -----------------------------------------------------------------
    def _put(self, cells, cut: bool) -> None:
        if cut:
            self.body -= set(cells)
        else:
            self.body |= {c for c in cells if c[1] >= 0}

    def ball(self, x, y, z, rx, ry=None, rz=None, cut: bool = False, low: float = -99, high: float = 99, power: float = 2) -> None:
        """An ellipsoid between two levels; a higher ``power`` makes it boxy, a lower one pointed."""
        k = self.k
        x, y, z, rx, ry, rz = x * k, y * k, z * k, rx * k, (ry or rx) * k, (rz or rx) * k
        self._put([(i, j, h) for i in range(math.floor(x - rx), math.ceil(x + rx) + 1) for j in range(max(math.floor(y - ry), round(low * k)), min(math.ceil(y + ry), round(high * k)) + 1)
                   for h in range(math.floor(z - rz), math.ceil(z + rz) + 1)
                   if (abs(i - x) / (rx + .3)) ** power + (abs(j - y) / (ry + .3)) ** power + (abs(h - z) / (rz + .3)) ** power <= 1], cut)

    def limb(self, points, r: float, r1: float | None = None, cut: bool = False) -> None:
        """A tube along a smooth way."""
        way, r1 = curve(points), r if r1 is None else r1
        for i, p in enumerate(way):
            self.ball(*p, max(.2, r + (r1 - r) * i / (len(way) - 1)), cut=cut)

    def lathe(self, x, z, y0, y1, radius, lobes: int = 0, deep: float = 0, twist: float = 0, bend=None) -> None:
        """Turned around an axis: ``radius(t)`` from the foot (0) to the top (1); lobes may wind around it and the axis may ``bend(t)``."""
        k = self.k
        lo, hi = round(y0 * k), round(y1 * k)
        for y in range(lo, hi + 1):
            t = (y - lo) / max(1, hi - lo)
            q = max(0, radius(t)) * k
            bx, bz = bend(t) if bend else (0, 0)
            cx, cz, m = (x + bx) * k, (z + bz) * k, math.ceil(q * (1 + deep)) + 1
            self._put([(i, y, j) for i in range(math.floor(cx) - m, math.ceil(cx) + m + 1) for j in range(math.floor(cz) - m, math.ceil(cz) + m + 1)
                       if math.hypot(i - cx, j - cz) <= q * (1 + deep * math.cos(lobes * math.atan2(j - cz, i - cx) + twist * t)) + .3], False)

    def box(self, x0, y0, z0, x1, y1, z1, cut: bool = False) -> None:
        a, c = [round(v * self.k) for v in (x0, y0, z0)], [round(v * self.k) for v in (x1, y1, z1)]
        self._put([(x, y, z) for x in range(a[0], c[0] + 1) for y in range(a[1], c[1] + 1) for z in range(a[2], c[2] + 1)], cut)

    def turned(self, x, y, z, half: float, yaw: float, tilt: float, roll: float = 0, flat: tuple = (1, 1, 1)) -> None:
        """A cube that stands askew."""
        k, h = self.k, half * self.k
        x, y, z, m = x * k, y * k, z * k, math.ceil(h * 1.8 * max(flat))
        cy, sy, ct, st, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt), math.cos(roll), math.sin(roll)
        found = []
        for i in range(math.floor(x - m), math.ceil(x + m) + 1):
            for j in range(math.floor(y - m), math.ceil(y + m) + 1):
                for l in range(math.floor(z - m), math.ceil(z + m) + 1):  # noqa: E741
                    u, v, w = i - x, j - y, l - z
                    v, w = v * ct - w * st, v * st + w * ct
                    u, w = u * cy - w * sy, u * sy + w * cy
                    u, v = u * cr - v * sr, u * sr + v * cr
                    if abs(u) <= h * flat[0] + .2 and abs(v) <= h * flat[1] + .2 and abs(w) <= h * flat[2] + .2:
                        found.append((i, j, l))
        self._put(found, False)

    # -- blocks ----------------------------------------------------------------
    def raise_(self, skin, floors=(0,), floor=None, ladder=None, inside="air") -> "Form":
        """Hollows out what has been collected and starts anew; ``skin`` is a pattern or tells the block of a place.

        The first floor is solid down to the ground; ``ladder`` is the place of a pole with a ladder that joins the floors.
        """
        b, body = self.b, self.body
        out = lambda p: p not in body and p[1] >= 0  # noqa: E731
        self.shell = {p for p in body if any(out((p[0] + d[0], p[1] + d[1], p[2] + d[2])) for d in SIX)}
        self.hollow = body - self.shell
        self.levels = levels = sorted({self.n(f) for f in floors}) if floors else []
        deck = floor or B.full(b.style.floor)
        for p in sorted(body):
            if p in self.shell:
                b.set(*p, self.of(skin, p))
            elif levels and p[1] < levels[0] or not levels:
                b.set(*p, self.of(skin, p) if inside == "air" else b.mix(inside))
            else:
                b.set(*p, self.of(deck, p) if p[1] in levels else inside)
        if ladder and len(levels) > 1:
            x, z = self.n(ladder[0]), self.n(ladder[1])
            for y in range(levels[0] + 1, levels[-1] + 1):
                b.set(x, y, z - 1, self.of(skin, (x, y, z - 1))), b.set(x, y, z, "ladder[facing=south]")
            b.set(x, levels[-1] + 1, z - 1, b.fence())
        self.body = set()
        return self

    def of(self, stuff, p):
        return self.b.mix(stuff(*p) if callable(stuff) else stuff)

    def solid(self, skin) -> None:
        """All of it full, as of horns and roots."""
        for p in sorted(self.body):
            self.b.set(*p, self.of(skin, p))
        self.body = set()

    def spots(self, share: float, block, where=None) -> None:
        """Changes some of the shell: lights, windows, pores."""
        for p in sorted(self.shell):
            if B.is_full(self.b.get(*p).name) and p[1] > 0 and (where is None or where(*p)) and self.b.chance(share):
                self.b.set(*p, self.of(block, p))

    def panes(self, block, gap: int = 4, high: int = 2) -> None:
        """Windows at the height of the eyes on every floor."""
        for y0 in self.levels:
            for x, y, z in sorted(self.shell):
                if y0 + 2 <= y < y0 + 2 + high and (x * 3 + z * 5) % (gap * 2) < 2 and any((x + d[0], y, z + d[2]) in self.hollow for d in B.SIDES.values()) and B.is_full(self.b.get(x, y, z).name):
                    self.b.set(x, y, z, block)

    def door(self, x: float = 0, z: float = 0, w: int = 1, h: int = 3, frame=None, real: str = "") -> None:
        """A way out to the south from the lowest floor at ``x``, ``z``, rounded at the top; ``real`` is the wood of a true door."""
        b, x, z, y0 = self.b, self.n(x), self.n(z), self.levels[0]
        solid = lambda zz: any((x, y, zz) in self.shell or (x, y, zz) in self.hollow or B.is_full(b.get(x, y, zz).name) for y in (y0 + 1, y0 + 2))  # noqa: E731
        end = z
        while end < z + 30 and solid(end + 1):
            end += 1
        for zz in range(z, end + 1):
            for dx in range(-w - 1, w + 2):
                for y in range(0, h + 2):
                    p = (x + dx, y0 + y, zz)
                    if y == 0:
                        if abs(dx) <= w and p not in self.hollow:
                            b.set(*p, self.of(frame or B.full(b.style.floor), p))
                    elif abs(dx) <= (w if y < h or not w else w - 1) and y <= h:
                        if p not in self.hollow or not b.empty(*p) and b.get(*p).name != "ladder":
                            b.set(*p, "air")
                    elif frame and p not in self.hollow and (zz > end - 2):
                        b.set(*p, self.of(frame, p))
        if real:
            for dx in range(-w, w + 1):
                for y in range(1, h + 1):
                    b.set(x + dx, y0 + y, end, self.of(frame or real + "_planks", (x, y, end)))
            b.door(x, y0 + 1, end, wood=real)
        for i in range(y0):                # steps down to the ground
            for dx in range(-w, w + 1):
                for y in range(0, y0 - i):
                    b.set(x + dx, y, end + 1 + i, self.of(frame or B.full(b.style.floor), (x + dx, y, end + 1 + i)))
                b.fill(x + dx, y0 - i, end + 1 + i, x + dx, y0 - i + 2, end + 1 + i, "air")
        b.entry = (x, end + 1 + y0)

    # -- pieces ----------------------------------------------------------------
    def vein(self, points, skin, r: float = 0, r1: float | None = None, keep: bool = False) -> None:
        """A solid cord, feeler or root along a smooth way."""
        k, way = self.k, curve(points)
        r1 = r if r1 is None else r1
        for i, (p, q) in enumerate(zip(way, way[1:])):
            t = (r + (r1 - r) * i / len(way)) * k
            line(self.b, [v * k for v in p], [v * k for v in q], self.b.mix(skin), t if t > .4 else 0, keep)

    def feeler(self, x, z, turn: float, reach: float, high: float, skin, r: float = 1.2, curl: float = 1.4, tip: str = "", y: float = 0) -> tuple:
        """An arm that grows out of the ground, bends outwards and curls at its end; tells where it ends."""
        pts, a = [], turn
        for i in range(7):
            t = i / 6
            a = turn + curl * t * t
            pts.append((x + math.cos(a) * reach * math.sin(t * 2), y + high * math.sin(t * 1.9) * (1 if t < .9 else .93), z + math.sin(a) * reach * math.sin(t * 2)))
        self.vein(pts, skin, r, .3)
        end = tuple(round(v * self.k) for v in pts[-1])
        if tip:
            self.b.set(*end, tip)
        return end

    def orb(self, x, y, z, r, block, core: str = "", keep: bool = False) -> None:
        k = self.k
        blob(self.b, x * k, y * k, z * k, max(.6, r * k), max(.6, r * k), max(.6, r * k), block, keep)
        if core:
            self.b.set(self.n(x), self.n(y), self.n(z), core)

    def hoop(self, x, y, z, r, skin, axis: str = "y", tilt: float = 0, thick: float = 0, part=None) -> None:
        """A ring around an axis, perhaps leaning; ``part`` tells which angles are there."""
        k = self.k
        m = math.ceil(r * k * 9)
        for i in range(m):
            a = 6.2832 * i / m
            if part and not part(a):
                continue
            u, v = math.cos(a) * r * k, math.sin(a) * r * k
            p = {"y": (u, v * math.sin(tilt), v * math.cos(tilt)), "z": (u, v * math.cos(tilt), v * math.sin(tilt)), "x": (v * math.sin(tilt), v * math.cos(tilt), u)}[axis]
            p = (x * k + p[0], y * k + p[1], z * k + p[2])
            if thick * k > .4:
                blob(self.b, *p, thick * k, thick * k, thick * k, skin)
            else:
                self.b.set(*(round(c) for c in p), self.b.mix(skin))

    def drop(self, x: int, y: int, z: int, block: str, many: int) -> None:
        """Something that hangs below a place, as long as it is free there."""
        for i in range(many):
            if not self.b.empty(x, y - i, z) or y - i < 1:
                break
            self.b.set(x, y - i, z, block)

    def below(self, share: float, block: str, many: int, outside: bool = True) -> None:
        """Threads or spikes under what hangs over."""
        for x, y, z in sorted(self.shell):
            if y > 3 and (x, y - 1, z) not in (self.hollow | self.shell if outside else self.shell) and self.b.empty(x, y - 1, z) and self.b.chance(share):
                self.drop(x, y - 1, z, block, self.b.rng.randint(1, many))


def grown(key: str, biomes: tuple = ()):
    """A kind drawn with a ``Form``: what comes out too large is grown anew, a little smaller."""
    def add(make):
        def build(b: Build) -> None:
            style = b.style
            for i in range(12):
                b.shrink = 1 - .035 * i
                make(b)
                x0, y0, z0, x1, y1, z1 = b.bounds()
                if x1 - x0 < LIMIT and z1 - z0 < LIMIT and y1 - y0 < LIMIT - 1:              # snow may lie on top
                    return
                b.cells, b.data, b.entities, b.style, b.entry, b.ropes = {}, {}, [], style, None, set()
            raise ValueError(f"{key} does not fit")
        build.__doc__ = make.__doc__
        kind(key, biomes)(build)
        return make
    return add


def patches(b: Build, stuff, share: float = .3, plants: tuple = ()) -> None:
    """The ground around takes on something of the building."""
    from .shapes import waves
    f = waves(b, 5)
    for (x, y, z), s in list(b.cells.items()):
        if y == 0 and s.name == b.style.ground and f(x, z) > 1 - share - .15 and b.get(x, 1, z).name in B.PLANTS | {"air"}:
            b.set(x, 0, z, b.mix(stuff)), b.set(x, 1, z, b.rng.choice(plants) if plants and b.chance(.3) else "air")


def skull_(turn: int = 8) -> object:
    return sign("skeleton_skull", rotation=turn)
