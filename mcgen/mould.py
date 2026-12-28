"""Figures drawn once and cast in three sizes: every measure is that of the medium one."""

from __future__ import annotations

import math

from . import blocks as B
from .build import Build
from .shapes import blob, line


class Mould:
    """``x`` 0 is the middle, ``y`` 0 rests on the ground and ``z`` grows to the front; ``twin`` adds the mirrored piece."""

    def __init__(self, b: Build, small: float = .7, medium: float = 1, large: float = 1.4, base: int = 1):
        self.b, self.k, self.base = b, b.pick(small, medium, large), base

    def _near(self, v) -> int:
        """The cell of a place, the one closest to the middle; places side by side stay side by side in every size."""
        return round(math.copysign(max(0, math.ceil((abs(v) - .5) * self.k - 1e-6)), v))

    def _span(self, v, w) -> tuple:
        """All cells of what reaches from one place to another."""
        v, w = min(v, w), max(v, w)
        far = lambda q: round(math.copysign(max(0, math.ceil((abs(q) + .5) * self.k - 1e-6) - 1), q))  # noqa: E731
        lo, hi = self._near(v) if v >= 0 else far(v), far(w) if w >= 0 else self._near(w)
        return (lo, hi) if lo <= hi else (self._near(v),) * 2

    def at(self, x, y, z) -> tuple:
        return self._near(x), self.base + self._near(y), self._near(z)

    def _sides(self, twin: bool) -> tuple:
        return (1, -1) if twin else (1,)

    def ball(self, x, y, z, rx, ry, rz, block, twin=False, hollow: float = 0, keep=False) -> None:
        k = self.k
        for s in self._sides(twin):
            blob(self.b, s * x * k, self.base + y * k, z * k, rx * k, ry * k, rz * k, block, keep, hollow)

    def bar(self, x, y, z, x1, y1, z1, block, r: float = 0, twin=False, keep=False) -> None:
        k, up = self.k, self.base
        for s in self._sides(twin):
            line(self.b, (s * x * k, up + y * k, z * k), (s * x1 * k, up + y1 * k, z1 * k), block, r * k if r * k > .35 else 0, keep)

    def box(self, x, y, z, x1, y1, z1, block, twin=False, keep=False) -> None:
        for s in self._sides(twin):
            (ax, bx), (ay, by), (az, bz) = self._span(s * x, s * x1), self._span(y, y1), self._span(z, z1)
            self.b.fill(ax, self.base + ay, az, bx, self.base + by, bz, block, keep)

    def dot(self, x, y, z, block, twin=False, keep=False) -> None:
        for s in self._sides(twin):
            self.b.set(*self.at(s * x, y, z), self.b.mix(block), keep)

    def drum(self, x, z, r, y, y1, block, inner: float = -1, twin=False) -> None:
        """A round pillar."""
        for s in self._sides(twin):
            px, _, pz = self.at(s * x, 0, z)
            low, high = self._span(y, y1)
            self.b.disc(px, pz, r * self.k, self.base + low, self.base + high, block, inner * self.k if inner > 0 else -1)

    def tube(self, x, y, z, z1, r, block, r1: float | None = None, inside=None, twin=False, flat: float = 1) -> None:
        """A round bar along ``z`` whose radius goes from ``r`` to ``r1``; ``inside`` makes it hollow."""
        k = self.k
        r1 = r if r1 is None else r1
        lo, hi = round(min(z, z1) * k), round(max(z, z1) * k)
        for s in self._sides(twin):
            for pz in range(lo, hi + 1):
                t = (pz - z * k) / ((z1 - z) * k) if z1 != z else 0
                q = max(0, (r + (r1 - r) * min(1, max(0, t))) * k)
                n = math.ceil(q) + 1
                cx, cy = s * x * k, self.base + y * k
                for px in range(math.floor(cx) - n, math.ceil(cx) + n + 1):
                    for py in range(math.floor(cy) - n, math.ceil(cy) + n + 1):
                        d = math.hypot(px - cx, (py - cy) / flat)
                        if d <= q + .3:
                            hole = inside is not None and d < q - .7 and pz not in (lo, hi)
                            self.b.set(px, py, pz, self.b.mix(inside if hole else block))

    def wheel(self, x, y, z, r, rim, spoke="", hub="", twin=False, wide: int = 1) -> None:
        """A wheel in the plane ``x``: a rim with spokes, or a full one without them."""
        q = max(1, r * self.k)
        for s in self._sides(twin):
            cx, cy, cz = self.at(s * x, y, z)
            cy = self.base + round(q) if y is None or y == r else cy
            for w in range(wide):
                for dy in range(-math.ceil(q), math.ceil(q) + 1):
                    for dz in range(-math.ceil(q), math.ceil(q) + 1):
                        d = math.hypot(dy, dz)
                        if d <= q + .35:
                            edge = d > q - .75
                            if edge or not spoke:
                                self.b.set(cx + s * w, cy + dy, cz + dz, rim)
                            elif dy == 0 or dz == 0 or abs(dy) == abs(dz):
                                self.b.set(cx + s * w, cy + dy, cz + dz, spoke)
                self.b.set(cx + s * w, cy, cz, hub or spoke or rim)

    def sheet(self, points, block, t: float = 0) -> None:
        """A flat piece between corners given in turn, as of a wing or a sail."""
        k, up = self.k, self.base
        p = [(x * k, up + y * k, z * k) for x, y, z in points]
        o = p[0]
        for a, c in zip(p[1:], p[2:]):
            n = max(1, math.ceil(max(math.dist(o, a), math.dist(o, c), math.dist(a, c)) * 1.6))
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    u, v = i / n, j / n
                    x, y, z = (o[m] + (a[m] - o[m]) * u + (c[m] - o[m]) * v for m in range(3))
                    self.b.set(round(x), round(y), round(z), self.b.mix(block))

    def wings(self, points, block) -> None:
        for s in (1, -1):
            self.sheet([(s * x, y, z) for x, y, z in points], block)

    def seat(self, x, y, z, wood: str = "dark_oak", way: str = "north", twin=False) -> None:
        for s in self._sides(twin):
            self.b.set(*self.at(s * x, y, z), self.b.stair(wood, way))

    def chest(self, x, y, z, way: str = "south", table: str = "village/village_plains_house") -> None:
        self.b.chest(*self.at(x, y, z), way, table)

    def barrel(self, x, y, z, table: str = "village/village_plains_house") -> None:
        self.b.barrel(*self.at(x, y, z), "up", table)

    def lamp(self, x, y, z, hanging: bool = False, twin=False) -> None:
        for s in self._sides(twin):
            self.b.lamp(*self.at(s * x, y, z), hanging)

    def on_top(self, x, z, block) -> None:
        """On the highest block there."""
        px, _, pz = self.at(x, 0, z)
        high = [p[1] for p, s in self.b.cells.items() if p[0] == px and p[2] == pz and s != B.AIR]
        if high:
            self.b.set(px, max(high) + 1, pz, block)

    def eye(self, x, y, z, block="black_concrete", white="", twin=True) -> None:
        """Pressed into the front of what is there."""
        for s in self._sides(twin):
            px, py, _ = self.at(s * x, y, z)
            front = [p[2] for p, c in self.b.cells.items() if p[0] == px and p[1] == py and c != B.AIR and p[2] >= round((z - 3) * self.k)]
            if front:
                self.b.set(px, py, max(front), block)
                if white:
                    self.b.set(px, py + 1, max(front), white) if (px, py + 1, max(front)) in self.b.cells else None
