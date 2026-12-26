"""Models, textures and words read from the player's own copy of the game.

Nothing of the game is shipped with the program.  Without an installed game
the preview falls back to plain colours (see :func:`guess`).
"""

from __future__ import annotations

import io
import json
import math
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

from . import blocks as B
from .figures import FIGURES
from .blocks import State

DEFAULTS = {"axis": "y", "facing": "north", "half": "bottom", "shape": "straight", "type": "bottom", "lit": "false",
            "hinge": "left", "open": "false", "part": "foot", "age": "0", "level": "0", "layers": "1",
            "flower_amount": "1", "face": "floor", "attachment": "floor", "rotation": "0", "candles": "1",
            "vertical_direction": "up", "thickness": "tip", "leaves": "none", "eggs": "1", "pickles": "1",
            "moisture": "0", "hanging": "false", "orientation": "north_up", "creaking_heart_state": "awake"}
RENAMED = {"chain": "iron_chain"}          # names of newer games

# The look of blocks that the game draws by other means than block models:
# boxes of ``(from, to, texture, (u, v))`` with the usual unfolding of a box.
_CHEST = [((1, 0, 1), (15, 10, 15), (0, 19)), ((1, 10, 1), (15, 15, 15), (0, 0)), ((7, 8, 0), (9, 12, 1), (0, 0))]
_SKULLS = {"skeleton_skull": "skeleton/skeleton", "wither_skeleton_skull": "skeleton/wither_skeleton",
           "zombie_head": "zombie/zombie", "creeper_head": "creeper/creeper", "piglin_head": "piglin/piglin"}
DYES = {"white": "#f9fffe", "orange": "#f9801d", "magenta": "#c74ebd", "light_blue": "#3ab3da",
        "yellow": "#fed83d", "lime": "#80c71f", "pink": "#f38baa", "gray": "#474f52", "light_gray": "#9d9d97",
        "cyan": "#169c9c", "purple": "#8932b8", "blue": "#3c44aa", "brown": "#835432", "green": "#5e7c16",
        "red": "#b02e26", "black": "#1d1d21"}


def find_jars(game: Path | None) -> list[Path]:
    """Jars of installed versions, the newest finished one first."""
    if game is None or not (game / "versions").is_dir():
        return []
    found = []
    for jar in (game / "versions").glob("*/*.jar"):
        try:
            with zipfile.ZipFile(jar) as z:
                about = json.loads(z.read("version.json"))
            found.append((bool(about.get("stable")), int(about.get("world_version", 0)), jar))
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            continue
    return [jar for *_, jar in sorted(found, reverse=True)]


def rgb(colour: str) -> tuple:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def words(game: Path | None, language: str) -> dict:
    """The game's own dictionary, for names of blocks."""
    code = {"pl": "pl_pl", "en": "en_us"}[language]
    try:
        if code == "en_us":
            with zipfile.ZipFile(find_jars(game)[0]) as z:
                return json.loads(z.read("assets/minecraft/lang/en_us.json"))
        indexes = sorted((game / "assets" / "indexes").glob("*.json"), key=lambda p: p.stat().st_mtime)
        for index in reversed(indexes):
            entry = json.loads(index.read_text("utf-8"))["objects"].get(f"minecraft/lang/{code}.json")
            path = entry and game / "assets" / "objects" / entry["hash"][:2] / entry["hash"]
            if path and path.is_file():
                return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError, KeyError, IndexError, AttributeError, zipfile.BadZipFile):
        pass
    return {}


class Face:
    """One flat four-cornered piece: a corner, two edges, and the same on its texture."""
    __slots__ = ("corner", "u", "v", "texture", "uv", "cull", "shade", "tint", "whole")

    def __init__(self, corner, u, v, texture, uv, cull, shade, tint, whole):
        self.corner, self.u, self.v = corner, u, v
        self.texture, self.uv, self.cull, self.shade = texture, uv, cull, shade
        self.tint, self.whole = tint, whole


SHADE = {"up": 1.08, "down": .55, "north": .9, "south": .9, "west": .72, "east": .72}


def _corners(a, b):
    """For every side of a box: its corners top left, top right and bottom left, seen from outside."""
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"up": ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)),
            "down": ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0)),
            "north": ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)),
            "south": ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)),
            "west": ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)),
            "east": ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1))}


def _auto_uv(side, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {"up": (x0, z0, x1, z1), "down": (x0, 16 - z1, x1, 16 - z0),
            "north": (16 - x1, 16 - y1, 16 - x0, 16 - y0), "south": (x0, 16 - y1, x1, 16 - y0),
            "west": (z0, 16 - y1, z1, 16 - y0), "east": (16 - z1, 16 - y1, 16 - z0, 16 - y0)}[side]


def _turn(points, axis: int, degrees: float, origin=(8, 8, 8), rescale: bool = False):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    i, j = ((1, 2), (2, 0), (0, 1))[axis]
    grow = 1 / max(abs(c), abs(s)) if rescale else 1
    out = np.array(points, float) - origin
    p, q = out[:, i].copy(), out[:, j].copy()
    out[:, i], out[:, j] = (p * c - q * s) * grow, (p * s + q * c) * grow
    return out + origin


def _side_of(normal) -> str:
    axis = int(np.argmax(np.abs(normal)))
    return (("west", "east"), ("down", "up"), ("north", "south"))[axis][int(normal[axis] > 0)]


class Assets:
    """Faces of block states and the textures they use."""

    def __init__(self, jar: Path | None = None):
        self.jar = jar
        self.zip = zipfile.ZipFile(jar) if jar else None
        self.names = set(self.zip.namelist()) if self.zip else set()
        self._faces: dict[State, list] = {}
        self._models: dict[str, dict] = {}
        self.textures: dict[str, int] = {}         # name -> number
        self.images: list[np.ndarray] = []
        self.clear: list[bool] = []                # has see-through pixels
        self.glassy: list[bool] = []               # has half see-through pixels

    # -- textures ----------------------------------------------------------
    def image(self, name: str) -> Image.Image | None:
        """A texture as ``block/stone``; the first picture of a moving one."""
        path = f"assets/minecraft/textures/{name}.png"
        if path not in self.names:
            return None
        picture = Image.open(io.BytesIO(self.zip.read(path))).convert("RGBA")
        if picture.height > picture.width and picture.height % picture.width == 0 and path + ".mcmeta" in self.names:
            picture = picture.crop((0, 0, picture.width, picture.width))
        return picture

    def add_texture(self, name: str, pixels: np.ndarray) -> None:
        """A picture of the program's own, for :meth:`add_cube`."""
        if name not in self.textures:
            self.textures[name] = len(self.images)
            self.images.append(pixels)
            self.clear.append(bool((pixels[..., 3] < 250).any()))
            self.glassy.append(False)

    def add_cube(self, name: str, sides: dict[str, str]) -> None:
        """A block of the program's own: a texture for every side."""
        uv = np.array([(0, 0), (1, 0), (0, 1)], float)
        self._faces[State(name)] = [self._face(np.array(p, float), uv, sides[side], side, {}, False)
                                    for side, p in _corners((0, 0, 0), (16, 16, 16)).items()]

    def _texture(self, name: str) -> int:
        name = name.removeprefix("minecraft:")
        if name not in self.textures:
            if name.startswith("#"):
                pixels = np.array([[[*rgb(name[:7]), 255 if len(name) == 7 else int(name[7:], 16)]]], np.uint8)
            else:
                picture = self.image(name)
                pixels = np.asarray(picture) if picture else np.array([[[200, 0, 200, 255]]], np.uint8)
            self.textures[name] = len(self.images)
            self.images.append(pixels)
            self.clear.append(bool((pixels[..., 3] < 250).any()))
            self.glassy.append(bool(((pixels[..., 3] > 20) & (pixels[..., 3] < 235)).any()))
        return self.textures[name]

    def known(self, state: State) -> bool:
        """Whether the game has the block, as far as its models tell."""
        name = RENAMED.get(state.name, state.name)
        return any(f"assets/minecraft/blockstates/{n}.json" in self.names for n in (name, state.name)) or \
            state.name in ("water", "lava")

    # -- models ------------------------------------------------------------
    def json(self, path: str) -> dict:
        path = f"assets/minecraft/{path}.json"
        return json.loads(self.zip.read(path)) if path in self.names else {}

    def _model(self, name: str) -> dict:
        name = name.removeprefix("minecraft:")
        if name not in self._models:
            data = self.json("models/" + name)
            found = {"textures": {}, "elements": []}
            if data.get("parent"):
                parent = self._model(data["parent"])
                found = {"textures": dict(parent["textures"]), "elements": parent["elements"]}
            found["textures"].update(data.get("textures", {}))
            if "elements" in data:
                found["elements"] = data["elements"]
            self._models[name] = found
        return self._models[name]

    @staticmethod
    def _fits(state: State, when: dict) -> tuple[bool, int]:
        """Whether a state meets the conditions, and how many of them are usual values."""
        usual = 0
        for key, value in when.items():
            have = state.get(key)
            if not have:
                have = DEFAULTS.get(key, "false")
                if key == "half" and value in ("upper", "lower"):
                    have = "lower"
                usual += have in str(value).split("|")
            elif have not in str(value).split("|"):
                return False, 0
        return True, usual

    def _variants(self, state: State) -> list[dict]:
        name = state.name
        data = self.json("blockstates/" + name) or self.json("blockstates/" + RENAMED.get(name, name))
        if "multipart" in data:
            found, usual = [], "true" if "mushroom" in name else "false"      # mushrooms have skin on all sides
            for part in data["multipart"]:
                when = part.get("when", {})
                options = when.get("OR") or ([{k: v for c in when["AND"] for k, v in c.items()}] if "AND" in when
                                             else [when])
                for option in options:
                    if all(self._fits(state, {k: v})[0] and
                           (state.get(k) or DEFAULTS.get(k, usual)) in str(v).split("|") for k, v in option.items()):
                        found.append(part["apply"])
                        break
        else:
            best, found = -1, []
            for key, apply in data.get("variants", {}).items():
                when = dict(p.split("=") for p in key.split(",")) if key else {}
                ok, usual = self._fits(state, when)
                if ok and usual > best:
                    best, found = usual, [apply]
        return [v[0] if isinstance(v, list) else v for v in found]

    def faces(self, state: State) -> list[Face]:
        if state not in self._faces:
            found = self._special(state)
            if found is None and self.zip:
                found = [f for v in self._variants(state) for f in self._bake(v)]
            self._faces[state] = found or self._plain(state)
        return self._faces[state]

    def _bake(self, variant: dict) -> list[Face]:
        model = self._model(variant["model"])
        names, out = model["textures"], []
        for element in model["elements"]:
            a, b = element["from"], element["to"]
            for side, face in element["faces"].items():
                points = np.array(_corners(a, b)[side], float)
                u0, v0, u1, v1 = face.get("uv") or _auto_uv(side, a, b)
                uv = np.array([(u0, v0), (u1, v0), (u0, v1)], float) / 16
                if face.get("rotation"):
                    ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                    k = face["rotation"] // 90
                    ring = ring[-k:] + ring[:-k]
                    uv = np.array([ring[0], ring[1], ring[3]], float) / 16
                turn = element.get("rotation")
                if turn:
                    origin, scale = turn.get("origin", (8, 8, 8)), turn.get("rescale", False)
                    if "axis" in turn:
                        points = _turn(points, "xyz".index(turn["axis"]), turn["angle"], origin, scale)
                    else:
                        for i, axis in enumerate("xyz"):
                            if turn.get(axis):
                                points = _turn(points, i, turn[axis], origin, scale)
                texture = face["texture"]
                for _ in range(8):
                    if isinstance(texture, dict):
                        texture = texture.get("sprite", "")
                    if not texture.startswith("#"):
                        break
                    texture = names.get(texture[1:], "")
                if not texture:
                    continue
                out.append(self._face(points, uv, texture, face.get("cullface"), variant,
                                      face.get("tintindex", -1) >= 0, not turn and element.get("shade", True)))
        return out

    def _face(self, points, uv, texture, cull, variant, tint, shaded=True) -> Face:
        for axis, key in ((0, "x"), (1, "y")):
            if variant.get(key):
                points = _turn(points, axis, -variant[key])
        points = points / 16
        u, v = points[1] - points[0], points[2] - points[0]
        side = _side_of(np.cross(v, u))
        if cull:                           # turned with the model
            normal = np.array([B.FACES.get(cull, B.FACES["down"])], float)
            for axis, key in ((0, "x"), (1, "y")):
                if variant.get(key):
                    normal = _turn(normal, axis, -variant[key], (0, 0, 0))
            cull = _side_of(normal[0])
        if variant.get("uvlock") and texture:
            uv = self._locked(points, side)
        whole = bool(cull) and np.allclose(sorted(map(float, np.abs(u) + np.abs(v))), (0, 1, 1), atol=1e-3)
        return Face(points[0], u, v, self._texture(texture), uv, cull, SHADE[side] if shaded else 1.0, tint, whole)

    @staticmethod
    def _locked(points, side):
        """Texture places by where the corners are, whatever the turn of the model."""
        x, y, z = points[:, 0], 1 - points[:, 1], points[:, 2]
        flat = {"up": (x, z), "down": (x, 1 - z), "north": (1 - x, y), "south": (x, y), "west": (z, y),
                "east": (1 - z, y)}[side]
        return np.stack(flat, axis=1)

    # -- blocks without a model --------------------------------------------
    def _box(self, a, b, texture, at, sheet, variant, upright=True) -> list[Face]:
        """A box whose sides lie on the texture the way the game unfolds them."""
        w, h, d = (b[i] - a[i] for i in range(3))
        u, v = at
        places = {"up": (u + d, v, u + d + w, v + d), "down": (u + d + w, v, u + d + 2 * w, v + d),
                  "west": (u, v + d, u + d, v + d + h), "north": (u + d, v + d, u + d + w, v + d + h),
                  "east": (u + d + w, v + d, u + 2 * d + w, v + d + h),
                  "south": (u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h)}
        out = []
        for side, (u0, v0, u1, v1) in places.items():
            if not upright:
                v0, v1 = v1, v0
            uv = np.array([(u0, v0), (u1, v0), (u0, v1)], float) / sheet
            out.append(self._face(np.array(_corners(a, b)[side], float), uv, texture, None, variant, False))
        return out

    def _special(self, state: State) -> list[Face] | None:
        name = state.name
        turn = {"north": 0, "east": 90, "south": 180, "west": 270}.get(state.get("facing", "north"), 0)
        if name == "mcgen_figure":
            size = .55 if state.get("young") == "true" else 1
            uv = np.zeros((3, 2))
            return [self._face(np.array(p, float), uv, colour, None, {"y": 360 - float(state.get("turn"))}, False)
                    for low, high, colour in FIGURES[state.get("name")]
                    for p in _corners([low[0] * size + 8, low[1] * size, low[2] * size + 8],
                                      [high[0] * size + 8, high[1] * size, high[2] * size + 8]).values()]
        if name == "bubble_column":
            name = "water"
        if name in ("water", "lava"):
            still = f"block/{name}_still" if self.zip else "#3f76e4b0" if name == "water" else "#e0701c"
            low = state.get("level", "0") in ("0", "8")
            box = _corners((0, 0, 0), (16, 14.2 if low else 8, 16))
            uv = np.array([(0, 0), (1, 0), (0, 1)], float)
            return [self._face(np.array(p, float), uv, still, side, {}, name == "water") for side, p in box.items()]
        if self.zip is None:
            return None
        if name in ("chest", "trapped_chest", "ender_chest") and "assets/minecraft/textures/entity/chest/normal.png" in self.names:
            sheet = {"chest": "normal", "trapped_chest": "trapped", "ender_chest": "ender"}[name]
            return [f for a, b, at in _CHEST for f in
                    self._box(a, b, f"entity/chest/{sheet}", at, (64, 64), {"y": turn}, upright=False)]
        head = name.replace("_wall_", "_")
        if head in _SKULLS:
            texture = "entity/" + _SKULLS[head]
            tall = 32 if head in ("skeleton_skull", "wither_skeleton_skull", "creeper_head") else 64
            low, back = (4, 8) if "_wall_" in name else (0, 4)
            if "_wall_" not in name:
                turn = int(state.get("rotation", "0")) * 22.5
            if "assets/minecraft/textures/" + texture + ".png" in self.names:
                return self._box((4, low, back), (12, low + 8, back + 8), texture, (0, 0), (64, tall), {"y": turn})
        if name.endswith("_banner"):
            cloth = DYES[name.replace("_wall_banner", "").replace("_banner", "")]
            on_wall = "_wall_" in name
            if not on_wall:
                turn = int(state.get("rotation", "0")) * 22.5
            z = 14 if on_wall else 6.5
            low = -14 if on_wall else 3
            parts = [((1.5, low, z), (14.5, low + 26, z + .8), cloth), ((1, low + 26, z), (15, low + 27, z + 1), "#6b5334")]
            if not on_wall:
                parts.append(((7.5, 0, 7.5), (8.5, 29, 8.5), "#6b5334"))
            uv = np.zeros((3, 2))
            return [self._face(np.array(p, float), uv, c, None, {"y": turn}, False)
                    for a, b, c in parts for p in _corners(a, b).values()]
        if name == "decorated_pot" and "assets/minecraft/textures/entity/decorated_pot/decorated_pot_side.png" in self.names:
            uv = np.array([(0, 0), (1, 0), (0, 1)], float)
            out = [self._face(np.array(p, float), uv, "entity/decorated_pot/decorated_pot_side", None, {}, False)
                   for s, p in _corners((1, 0, 1), (15, 16, 15)).items() if s not in ("up", "down")]
            top = [self._face(np.array(p, float), np.zeros((3, 2)), "#8a4a33", None, {}, False) for a, b in (
                ((1, 0, 1), (15, 16, 15)), ((5, 16, 5), (11, 20, 11))) for s, p in _corners(a, b).items()
                if s == "up" or a[1]]
            return out + top
        if name == "bell":
            out = [f for v in self._variants(state) for f in self._bake(v)]
            uv = np.zeros((3, 2))
            return out + [self._face(np.array(p, float), uv, "#d9a93a", None, {}, False) for a, b in (
                ((5, 6, 5), (11, 13, 11)), ((4, 4, 4), (12, 6, 12))) for p in _corners(a, b).values()]
        return None

    # -- without the game ---------------------------------------------------
    def _plain(self, state: State) -> list[Face]:
        """A block in one colour, in about the shape it has in the game."""
        name = state.name
        if name in ("air", "structure_void", "cave_air", "light"):
            return []
        whole = B.is_full(name)
        boxes = [((0, 0, 0), (16, 16, 16))]
        facing = state.get("facing", "north")
        turn = {"north": 0, "east": 90, "south": 180, "west": 270}.get(facing, 0)
        if name.endswith("_leaves") or whole or "glass" in name and "pane" not in name:
            pass
        elif name.endswith("_slab"):
            low = 8 if state.get("type", "bottom") == "top" else 0
            boxes = [((0, low, 0), (16, low + 8, 16))]
        elif name.endswith("_stairs"):
            low = 8 if state.get("half", "bottom") == "top" else 0
            boxes = [((0, low, 0), (16, low + 8, 16)), ((0, 8 - low, 0), (16, 16 - low, 8))]
        elif name.endswith(("_fence", "_wall")) or name in ("chain", "end_rod", "lightning_rod", "iron_bars") or \
                name.endswith("_pane"):
            r = 4 if name.endswith("_wall") else 2 if name.endswith("_fence") else 1
            boxes = [((8 - r, 0, 8 - r), (8 + r, 16, 8 + r))]
            for side, (dx, _, dz) in B.SIDES.items():
                if state.get(side, "false") not in ("false", "none"):
                    a, b = [8 - r, 0 if r == 1 else 5, 8 - r], [8 + r, 16 if r == 1 else 14, 8 + r]
                    i, way = (0, dx) if dx else (2, dz)
                    a[i], b[i] = (0, 8 - r) if way < 0 else (8 + r, 16)
                    boxes.append((tuple(a), tuple(b)))
            turn = 0
        elif name.endswith("_carpet") or name in ("snow", "lily_pad") or name.endswith("_pressure_plate"):
            boxes = [((0, 0, 0), (16, 1, 16))]
        elif name.endswith("_trapdoor") and state.get("open", "false") == "false":
            low = 13 if state.get("half", "bottom") == "top" else 0
            boxes = [((0, low, 0), (16, low + 3, 16))]
        elif name.endswith(("_door", "_trapdoor")) or name == "ladder" or name.endswith("_wall_banner"):
            boxes = [((0, 0, 13), (16, 16, 16))]
        elif name.endswith("_bed"):
            boxes = [((0, 3, 0), (16, 9, 16))]
        elif name in ("dirt_path", "farmland"):
            boxes = [((0, 0, 0), (16, 15, 16))]
        elif name in B.PLANTS:
            boxes = [((6, 0, 6), (10, 10, 10))]
        elif "chest" in name or "cauldron" in name or name in ("composter", "enchanting_table"):
            boxes = [((1, 0, 1), (15, 14, 15))]
        else:
            boxes = [((5, 0, 5), (11, 9, 11))]
        colour = guess(name)
        uv, out = np.zeros((3, 2)), []
        for a, b in boxes:
            for side, p in _corners(a, b).items():
                out.append(self._face(np.array(p, float), uv, colour, side if whole else None, {"y": turn}, False))
        return out

    @lru_cache(maxsize=None)
    def opaque(self, state: State) -> bool:
        """Whether nothing can be seen through the block."""
        faces = self.faces(state)
        return sum(f.whole and not self.clear[f.texture] for f in faces) >= 6


_WOOD = {"oak": "#a2834f", "spruce": "#735531", "birch": "#c0af79", "jungle": "#a07351", "acacia": "#a85a32",
         "dark_oak": "#432b14", "mangrove": "#763631", "cherry": "#e3b3ad", "pale_oak": "#e4dad8",
         "bamboo": "#c1ad50", "crimson": "#653147", "warped": "#2b6963"}
_WORDS = (("leaves", "#4d7a2c"), ("glass", "#cfe6ea90"), ("prismarine", "#63a090"), ("red_sand", "#b8622a"),
          ("sand", "#dccf9f"), ("deepslate", "#50505a"), ("blackstone", "#33303a"), ("red_nether", "#460709"),
          ("nether_brick", "#2c161a"), ("netherrack", "#622626"), ("mud", "#89684f"), ("brick", "#96614f"),
          ("end_stone", "#dbdf9e"), ("purpur", "#a97da9"), ("quartz", "#ece6df"), ("grass", "#79a04b"),
          ("moss", "#596e2d"), ("dirt", "#866043"), ("podzol", "#5b3f18"), ("terracotta", "#985e43"),
          ("lantern", "#e0a040"), ("torch", "#ffd070"), ("water", "#3f76e4"), ("snow", "#f4fbfb"), ("ice", "#8fb4f8"),
          ("gold", "#f2cf3d"), ("iron", "#d8d8d8"), ("copper", "#c06b4f"), ("hay", "#c5a52b"), ("gravel", "#837f7e"),
          ("bone", "#e0dcc6"), ("basalt", "#48484e"), ("obsidian", "#0f0a18"), ("sculk", "#0c1d24"),
          ("granite", "#956755"), ("diorite", "#bcbcbe"), ("calcite", "#dfe0dc"), ("tuff", "#6c6d66"))


def guess(name: str) -> str:
    """A colour by the words in the name."""
    for wood in sorted(_WOOD, key=len, reverse=True):
        if wood + "_" in name and "leaves" not in name:
            return _WOOD[wood]
    for dye in sorted(DYES, key=len, reverse=True):
        if name.startswith(dye + "_") and name != "red_sand":
            return DYES[dye]
    return next((c for word, c in _WORDS if word in name), "#7d7d7d")
