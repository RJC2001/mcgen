"""Draws a structure in three dimensions with nothing but numpy.

Parallel projection, as in the drawings of blocks in the game's inventory.
Every face is a parallelogram, so a pixel's place on it, its texture and its
depth follow from one small matrix; all pixels of thousands of faces are worked
out at once and the nearest one wins.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image

from . import blocks as B
from .assets import Assets, rgb
from .blocks import AIR

CHUNK = 2_500_000                      # pixels worked out at a time
CONSTANT = {"birch_leaves": "#80a755", "spruce_leaves": "#619961", "lily_pad": "#208030"}
GLOWING = ("lantern", "torch", "glowstone", "shroomlight", "lava", "fire", "jack_o_lantern", "sea_lantern",
           "end_rod", "froglight", "magma_block", "portal")


class Mesh:
    """The faces of a structure that can be seen, ready to be drawn from any side."""

    def __init__(self, assets: Assets, cells: dict, style=None, below: int | None = None):
        """``below`` leaves out all levels above it, so the inside shows."""
        shown = {p: s for p, s in cells.items() if s != AIR and s.name != "structure_void"
                 and (below is None or p[1] <= below)}
        self.empty = not shown
        if self.empty:
            return
        xs, ys, zs = zip(*shown)
        self.low, self.high = np.array([min(xs), min(ys), min(zs)]), np.array([max(xs), max(ys), max(zs)]) + 1
        whole = [p for p, s in cells.items() if s != AIR]
        self.frame = (np.array([min(p[i] for p in whole) for i in range(3)]),
                      np.array([max(p[i] for p in whole) for i in range(3)]) + 1)
        size = self.high - self.low + 2
        solid = np.zeros(size, bool)               # with an empty cell all around
        kinds: dict = {}
        for p, s in shown.items():
            kinds.setdefault(s, []).append(p)
            if assets.opaque(s):
                solid[tuple(np.array(p) - self.low + 1)] = True
        columns = {k: [] for k in ("corner", "u", "v", "uv0", "uvu", "uvv", "tex", "light", "tint", "glass")}
        for state, places in kinds.items():
            places = np.array(places)
            index = places - self.low + 1
            glows = any(w in state.name for w in GLOWING)
            tint = self._tint(state.name, style)
            for face in assets.faces(state):
                keep = np.ones(len(places), bool)
                if face.cull:
                    step = np.array(B.FACES[face.cull])
                    near = index + step
                    keep = ~solid[near[:, 0], near[:, 1], near[:, 2]]
                    if state.name in ("water", "lava") or "glass" in state.name or state.name.endswith("ice"):
                        same = np.array([shown.get(tuple(p + step), AIR).name == state.name for p in places])
                        keep &= ~same
                if not keep.any():
                    continue
                n = int(keep.sum())
                columns["corner"].append(places[keep] + face.corner)
                for key, value in (("u", face.u), ("v", face.v), ("uv0", face.uv[0]),
                                   ("uvu", face.uv[1] - face.uv[0]), ("uvv", face.uv[2] - face.uv[0])):
                    columns[key].append(np.broadcast_to(value, (n, len(value))))
                columns["tex"].append(np.full(n, face.texture))
                columns["tint"].append(np.broadcast_to(tint if face.tint else (1., 1., 1.), (n, 3)))
                columns["glass"].append(np.full(n, assets.glassy[face.texture]))
                light = np.full((n, 4), 1.1 if glows else face.shade)
                if face.cull and not glows and face.whole:
                    light *= self._corners(solid, index[keep], face)
                columns["light"].append(light)
        for key, parts in columns.items():
            setattr(self, key, np.concatenate(parts))
        # all textures in one row of pixels
        self.pixels = np.concatenate([i.reshape(-1, 4) for i in assets.images])
        sizes = np.array([i.shape[:2] for i in assets.images])
        self.tall, self.wide = sizes[:, 0], sizes[:, 1]
        self.start = np.concatenate([[0], np.cumsum(self.tall * self.wide)[:-1]])

    @staticmethod
    def _tint(name: str, style) -> tuple:
        if name in CONSTANT:
            colour = CONSTANT[name]
        elif style is None:
            colour = "#79c05a"
        elif "water" in name:
            colour = style.water
        elif name.endswith("leaves") or name == "vine":
            colour = style.foliage
        else:
            colour = style.grass
        return tuple(c / 255 for c in rgb(colour))

    @staticmethod
    def _corners(solid, index, face) -> np.ndarray:
        """Darker corners where blocks meet, for the four corners of a face."""
        out = index + np.array(B.FACES[face.cull])
        u, v = np.rint(face.u).astype(int), np.rint(face.v).astype(int)
        at = lambda d: solid[tuple(np.clip(out + d, 0, np.array(solid.shape) - 1).T)].astype(int)  # noqa: E731
        light = []
        for su, sv in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            a, b, c = at(su * u), at(sv * v), at(su * u + sv * v)
            dark = np.where(a & b, 3, a + b + c)
            light.append(1 - .17 * dark)
        return np.stack(light, axis=1)

    def draw(self, wide: int, high: int, yaw: float = 35, pitch: float = 30, zoom: float = 1.0,
             smooth: int = 1, back=(0, 0, 0, 0)) -> Image.Image:
        """A picture seen from ``yaw`` degrees off the south, ``pitch`` degrees up."""
        w, h = wide * smooth, high * smooth
        if self.empty:
            return Image.new("RGBA", (wide, high), back)
        a, t = math.radians(yaw), math.radians(pitch)
        right = np.array([math.cos(a), 0, -math.sin(a)])
        ahead = np.array([math.sin(a) * math.cos(t), math.sin(t), math.cos(a) * math.cos(t)])   # towards the eye
        down = -np.cross(ahead, right)
        low, tip = self.frame
        middle = (low + tip) / 2
        corners = np.array([[(low, tip)[i][0], (low, tip)[j][1], (low, tip)[k][2]]
                            for i in (0, 1) for j in (0, 1) for k in (0, 1)]) - middle
        scale = zoom * .95 * min(w / (2 * np.abs(corners @ right).max()), h / (2 * np.abs(corners @ down).max()))
        view = np.stack([right * scale, down * scale])
        corner, u, v = (self.corner - middle) @ view.T + (w / 2, h / 2), self.u @ view.T, self.v @ view.T
        det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
        ends = np.stack([corner, corner + u, corner + v, corner + u + v])
        lo = np.maximum(np.floor(ends.min(axis=0)), 0).astype(int)
        hi = np.minimum(np.ceil(ends.max(axis=0)), (w, h)).astype(int)
        seen = np.nonzero((det > 1e-6) & (hi > lo).all(axis=1))[0]
        colour = np.zeros((w * h, 3), np.float32)
        nearest = np.full(w * h, np.iinfo(np.int64).min)
        glass_near = nearest.copy()
        depth0 = (self.corner - middle) @ ahead
        self._pass(seen[~self.glass[seen]], nearest, w, corner, u, v, det, lo, hi, depth0, ahead)
        self._pass(seen[self.glass[seen]], glass_near, w, corner, u, v, det, lo, hi, depth0, ahead, nearest)
        hit = nearest != np.iinfo(np.int64).min
        packed = nearest[hit] & 0xFFFFFF
        colour[hit] = np.stack([packed >> 16, packed >> 8 & 255, packed & 255], axis=1)
        cover = hit.astype(np.float32)
        pane = glass_near != np.iinfo(np.int64).min
        packed = glass_near[pane] & 0xFFFFFFFF
        share = ((packed >> 24).astype(np.float32) / 255)[:, None]
        over = np.stack([packed >> 16 & 255, packed >> 8 & 255, packed & 255], axis=1)
        under = cover[pane][:, None]
        total = share + under * (1 - share)
        colour[pane] = (over * share + colour[pane] * under * (1 - share)) / np.maximum(total, 1e-6)
        cover[pane] = total[:, 0]
        ground = np.array(back, np.float32)
        alpha = cover[:, None] + ground[3] / 255 * (1 - cover[:, None])
        colour = np.where(alpha > 0, (colour * cover[:, None] + ground[:3] * ground[3] / 255 * (1 - cover[:, None]))
                          / np.maximum(alpha, 1e-6), 0)
        picture = np.concatenate([colour, alpha * 255], axis=1).clip(0, 255).astype(np.uint8).reshape(h, w, 4)
        image = Image.fromarray(picture, "RGBA")
        if smooth > 1:
            image = image.convert("RGBa").resize((wide, high), Image.BOX).convert("RGBA")
        return image

    def _pass(self, chosen, nearest, w, corner, u, v, det, lo, hi, depth0, ahead, limit=None) -> None:
        if not len(chosen):
            return
        size = hi[chosen] - lo[chosen]
        count = size[:, 0] * size[:, 1]
        ends = np.cumsum(count)
        parts = np.split(np.arange(len(chosen)), np.searchsorted(ends, np.arange(CHUNK, ends[-1], CHUNK)))
        for part in parts:
            if not len(part):
                continue
            face = chosen[part]
            n = count[part]
            which = np.repeat(np.arange(len(face)), n)
            step = np.arange(len(which)) - np.repeat(np.cumsum(n) - n, n)
            across = size[part, 0][which]
            px, py = lo[face, 0][which] + step % across, lo[face, 1][which] + step // across
            f = face[which]
            dx, dy = px + .5 - corner[f, 0], py + .5 - corner[f, 1]
            d = det[f]
            s, t = (dx * v[f, 1] - dy * v[f, 0]) / d, (dy * u[f, 0] - dx * u[f, 1]) / d
            inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
            f, s, t, at = f[inside], s[inside], t[inside], py[inside] * w + px[inside]
            tex = self.tex[f]
            tw, th = self.wide[tex], self.tall[tex]
            tu = np.clip(((self.uv0[f, 0] + s * self.uvu[f, 0] + t * self.uvv[f, 0]) * tw).astype(int), 0, tw - 1)
            tv = np.clip(((self.uv0[f, 1] + s * self.uvu[f, 1] + t * self.uvv[f, 1]) * th).astype(int), 0, th - 1)
            texel = self.pixels[self.start[tex] + tv * tw + tu]
            keep = texel[:, 3] > (20 if limit is not None else 100)
            f, s, t, at, texel = f[keep], s[keep], t[keep], at[keep], texel[keep]
            depth = depth0[f] + s * (self.u[f] @ ahead) + t * (self.v[f] @ ahead)
            c = self.light[f]
            light = (c[:, 0] * (1 - s) + c[:, 1] * s) * (1 - t) + (c[:, 2] * (1 - s) + c[:, 3] * s) * t
            col = np.minimum(texel[:, :3] * self.tint[f] * light[:, None], 255).astype(np.int64)
            key = ((depth * 65536).astype(np.int64) << 32) | (texel[:, 3].astype(np.int64) << 24) | \
                (col[:, 0] << 16) | (col[:, 1] << 8) | col[:, 2]
            if limit is not None:
                front = key > limit[at]
                key, at = key[front], at[front]
            np.maximum.at(nearest, at, key)
