"""Pictures of the window: letters, buttons, icons and mouse pointers.

They come from the player's own copy of the game (its font, its buttons, its
items).  What the game does not have is drawn here in the same manner, and so
is everything when no game is installed.
"""

from __future__ import annotations

import io
import struct
import threading
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

from .assets import Assets, rgb
from .blocks import parse
from .render import Mesh

TEXT, MUTED, GREEN, GOLD = "#f4f4ee", "#a9ada2", "#8fd65a", "#ffd84a"

# Pointer: (item of the game, mirrored, hot spot on its 16x16 picture)
POINTERS = {
    "arrow": ("arrow", True, (1, 1)),
    "click": ("diamond_sword", True, (0, 0)),
    "build": ("diamond_pickaxe", True, (2, 2)),
    "write": ("feather", False, (1, 14)),
    "look": ("spyglass", True, (2, 2)),
    "turn": ("compass_00", False, (8, 8)),
    "layers": ("diamond_shovel", False, (1, 14)),
    "volume": ("goat_horn", False, (3, 3)),
    "world": ("filled_map", False, (8, 8)),
    "save": ("writable_book", False, (4, 4)),
    "copy": ("paper", False, (4, 3)),
    "wait": ("clock_00", False, (8, 8)),
    "no": ("barrier", False, (8, 8)),
}
SYSTEM_POINTERS = {"arrow": "arrow", "write": "xterm", "look": "hand2", "turn": "fleur", "wait": "watch", "no": "no",
                   "layers": "sb_h_double_arrow", "volume": "sb_h_double_arrow"}
PLAIN_ITEMS = {"spyglass": "#c9803c", "name_tag": "#d9c9a0", "filled_map": "#d8cda0", "writable_book": "#7a4a2a"}


# Signs the game does not have, in its manner: a letter is a colour, a dot is nothing.
COLOURS = {"w": "#f4f4f4", "r": "#d4213d", "b": "#21407f", "k": "#1c1c1c", "g": "#8fd65a", "d": "#4f8a2c"}
FLAGS = {
    "pl": ("w" * 17,) * 5 + ("r" * 17,) * 6,
    "en": ("rrwbbbwrrrwbbbwrr", "wrrwbbwrrrwbbwrrw", "bwwrrwwrrrwwrrwwb", "wwwwwwwrrrwwwwwww", "rrrrrrrrrrrrrrrrr", "rrrrrrrrrrrrrrrrr",
           "rrrrrrrrrrrrrrrrr", "wwwwwwwrrrwwwwwww", "bwwrrwwrrrwwrrwwb", "wrrwbbwrrrwbbwrrw", "rrwbbbwrrrwbbbwrr"),
}
RESTORE = ("................", "......kkkkk..k..", "....kkgggggkkgk.", "...kggggggggggk.", "..kgggdkkkdgggk.", "..kggdk...kgggk.", ".kggdk...kggggk.",
           ".kggk....kkkkkk.", ".kggk...........", ".kggdk.....kkk..", "..kggdk...kggk..", "..kgggdkkkdggk..", "...kggggggggk...", "....kkgggggk....",
           "......kkkkk.....", "................")


def drawn(rows: tuple) -> Image.Image:
    """A picture written down in letters."""
    picture = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, letter in enumerate(row):
            if letter != ".":
                picture.putpixel((x, y), (*rgb(COLOURS[letter]), 255))
    return picture


def die_picture(value: int) -> np.ndarray:
    """A side of a die in 16 by 16 pixels."""
    side = np.zeros((16, 16, 4), np.uint8)
    side[:] = (238, 236, 226, 255)
    side[[0, -1], :] = side[:, [0, -1]] = (196, 192, 178, 255)
    spots = {1: [(7, 7)], 2: [(3, 3), (11, 11)], 3: [(3, 3), (7, 7), (11, 11)],
             5: [(3, 3), (3, 11), (7, 7), (11, 3), (11, 11)]}[value]
    for x, y in spots:
        side[y:y + 2, x:x + 2] = (40, 44, 40, 255)
    return side


class Skin:
    def __init__(self, assets: Assets):
        self.assets = assets
        self.lock = threading.RLock()                      # the models are read by one thread at a time
        self._kept: dict[tuple, Image.Image] = {}
        self._letters: dict[str, Image.Image] = {}
        self._read_font()
        for number in (1, 2, 5, 3):
            assets.add_texture(f"mcgen/die{number}", die_picture(number))
        assets.add_cube("mcgen_die", {"up": "mcgen/die5", "south": "mcgen/die2", "east": "mcgen/die3",
                                      "north": "mcgen/die1", "west": "mcgen/die1", "down": "mcgen/die1"})

    # -- letters -----------------------------------------------------------
    def _read_font(self) -> None:
        for provider in self.assets.json("font/include/default").get("providers", []):
            if provider.get("type") != "bitmap":
                continue
            sheet = self.assets.image(provider["file"].removeprefix("minecraft:").removesuffix(".png"))
            if sheet is None:
                continue
            rows = provider["chars"]
            w, h = sheet.width // len(rows[0]), sheet.height // len(rows)
            if h > 12:
                continue
            for r, row in enumerate(rows):
                for c, letter in enumerate(row):
                    if letter in ("\0", " ") or letter in self._letters:
                        continue
                    cell = sheet.crop((c * w, r * h, c * w + w, r * h + h))
                    box = cell.getchannel("A").getbbox()
                    if box:
                        # on a line twelve high, with the foot of the letters on the ninth
                        glyph = Image.new("L", (box[2], 12))
                        glyph.paste(cell.getchannel("A").crop((0, 0, box[2], h)), (0, 10 - provider["ascent"] - 1))
                        self._letters[letter] = glyph

    def text(self, words: str, colour: str = TEXT, scale: int = 2, shadow: bool = True) -> Image.Image:
        """A line of text in the font of the game."""
        key = ("text", words, colour, scale, shadow)
        if key in self._kept:
            return self._kept[key]
        if not self._letters:
            picture = self._plain_text(words, colour, scale)
        else:
            glyphs = [self._letters.get(c) or (None if c == " " else self._letters.get("?")) for c in words]
            wide = sum(g.width + 1 if g else 4 for g in glyphs) + 1
            mask, x = Image.new("L", (max(1, wide), 13)), 0
            for g in glyphs:
                if g:
                    mask.paste(g, (x, 0))
                x += g.width + 1 if g else 4
            picture = Image.new("RGBA", mask.size)
            if shadow:
                dark = tuple(c // 4 for c in rgb(colour))
                picture.paste(Image.new("RGBA", mask.size, (*dark, 255)), (1, 1), mask)
            picture.paste(Image.new("RGBA", mask.size, (*rgb(colour), 255)), (0, 0), mask)
            picture = picture.resize((picture.width * scale, picture.height * scale), Image.NEAREST)
        self._kept[key] = picture
        return picture

    @staticmethod
    def _plain_text(words: str, colour: str, scale: int) -> Image.Image:
        try:
            font = ImageFont.truetype("seguisb.ttf", 7 * scale)
        except OSError:
            font = ImageFont.load_default(7 * scale)
        picture = Image.new("RGBA", (max(1, int(font.getlength(words)) + 2), 13 * scale))
        ImageDraw.Draw(picture).text((0, scale), words, fill=colour, font=font)
        return picture

    # -- buttons -----------------------------------------------------------
    def button(self, wide: int, high: int, look: str = "", scale: int = 2) -> Image.Image:
        """The game's button: ``""``, ``hover``, ``on`` (chosen), ``main`` or ``off``."""
        key = ("button", wide, high, look, scale)
        if key in self._kept:
            return self._kept[key]
        name = {"hover": "button_highlighted", "main_hover": "button_highlighted", "off": "button_disabled"}.get(look, "button")
        source = self.assets.image("gui/sprites/widget/" + name)
        w, h = max(8, wide // scale), max(8, high // scale)
        if source is not None:
            picture = Image.new("RGBA", (w, h))
            e = 3
            for y0, y1, ty, th in ((0, e, 0, e), (e, source.height - e, e, h - 2 * e),
                                   (source.height - e, source.height, h - e, e)):
                for x0, x1, tx, tw in ((0, e, 0, e), (e, source.width - e, e, w - 2 * e),
                                       (source.width - e, source.width, w - e, e)):
                    part = source.crop((x0, y0, x1, y1))
                    for px in range(0, tw, part.width):
                        for py in range(0, th, part.height):
                            piece = part.crop((0, 0, min(part.width, tw - px), min(part.height, th - py)))
                            picture.paste(piece, (tx + px, ty + py))
        else:
            tone = {"hover": 130, "main_hover": 130, "off": 48}.get(look, 105)
            picture = Image.new("RGBA", (w, h), (tone, tone, tone, 255))
            draw = ImageDraw.Draw(picture)
            draw.line((1, 1, w - 2, 1), fill=(tone + 50,) * 3)
            draw.line((1, 1, 1, h - 2), fill=(tone + 50,) * 3)
            draw.line((1, h - 2, w - 2, h - 2), fill=(tone - 35,) * 3)
            draw.rectangle((0, 0, w - 1, h - 1), outline="white" if "hover" in look else "black")
        if look in ("on", "main", "main_hover"):           # the green of the chosen and of the main button
            pixels = np.asarray(picture).astype(float)
            grey = pixels[..., :3].mean(axis=2, keepdims=True)
            tint = np.array([.62, 1.12, .42])
            pixels[..., :3] = np.where(grey > 235, 255, (grey * tint * (1.18 if look == "main_hover" else 1.05)).clip(0, 255))
            picture = Image.fromarray(pixels.astype(np.uint8), "RGBA")
        picture = picture.resize((w * scale, h * scale), Image.NEAREST)
        if picture.size != (wide, high):
            picture = picture.resize((wide, high), Image.NEAREST)
        self._kept[key] = picture
        return picture

    def backdrop(self, wide: int, high: int, block: str = "block/dirt", scale: int = 4, dark: float = .28) -> Image.Image:
        """A wall of one block, darkened, as behind the menus of the game."""
        tile = self.assets.image(block) or Image.new("RGBA", (16, 16), "#6d6d6d")
        tile = ImageEnhance.Brightness(tile.convert("RGB")).enhance(dark)
        tile = tile.resize((16 * scale, 16 * scale), Image.NEAREST)
        picture = Image.new("RGB", (max(1, wide), max(1, high)))
        for x in range(0, wide, tile.width):
            for y in range(0, high, tile.height):
                picture.paste(tile, (x, y))
        return picture

    # -- icons -------------------------------------------------------------
    def icon(self, name: str, side: int) -> Image.Image:
        """``item:x``, ``gui:x``, ``block:state`` or ``cubes:n`` as a square picture."""
        key = ("icon", name, side)
        if key in self._kept:
            return self._kept[key]
        with self.lock:
            kind, _, what = name.partition(":")
            if kind == "block":
                picture = self.scene({(0, 0, 0): parse(what)}, side)
            elif kind == "cubes":          # more blocks for a bigger size
                n = int(what)
                cells = {(x, y, z): parse("oak_planks") for x in range(n) for y in range(n) for z in range(n)}
                part = self.scene(cells, max(8, side * (n + 1) // 4))
                picture = Image.new("RGBA", (side, side))
                picture.paste(part, ((side - part.width) // 2, side - part.height))
            else:
                folder = "item/" if kind == "item" else "gui/sprites/"
                source = self.assets.image(folder + what) or self._own(what)
                times = side / max(source.size)
                fit = max(1, int(times)) if times >= 1 else times
                source = source.resize((round(source.width * fit), round(source.height * fit)),
                                       Image.NEAREST if times >= 1 else Image.LANCZOS)
                picture = Image.new("RGBA", (side, side))
                picture.paste(source, ((side - source.width) // 2, (side - source.height) // 2))
            self._kept[key] = picture
        return self._kept[key]

    @staticmethod
    def flag(code: str, scale: int = 2) -> Image.Image:
        """The flag of a language."""
        flag = drawn(FLAGS[code])
        return flag.resize((flag.width * scale, flag.height * scale), Image.NEAREST)

    def scene(self, cells: dict, side: int, style=None) -> Image.Image:
        return Mesh(self.assets, cells, style).draw(side, side, 45, 30, smooth=3 if side < 200 else 2)

    def _own(self, what: str) -> Image.Image:
        """Simple signs for when there is no game to take them from."""
        picture = Image.new("RGBA", (16, 16))
        draw = ImageDraw.Draw(picture)
        word = what.rsplit("/", 1)[-1]
        if word == "restore":
            return drawn(RESTORE)
        if word.startswith("page_backward"):
            draw.polygon([(11, 2), (4, 8), (11, 14)], fill=TEXT)
        elif word.startswith("page_forward"):
            draw.polygon([(4, 2), (11, 8), (4, 14)], fill=TEXT)
        elif word == "checkmark" or word == "accept":
            draw.line([(3, 8), (7, 12), (13, 4)], fill=GREEN, width=2)
        elif word in ("reject", "barrier", "cancel"):
            draw.line([(3, 3), (12, 12)], fill="#e05040", width=2)
            draw.line([(12, 3), (3, 12)], fill="#e05040", width=2)
        elif word.endswith("mute_button"):
            draw.polygon([(2, 6), (5, 6), (9, 2), (9, 13), (5, 9), (2, 9)], fill=TEXT)
            if word == "mute_button":
                draw.arc((7, 3, 14, 12), -60, 60, fill=TEXT)
        elif word.endswith("_spawn_egg"):
            tone = sum(map(ord, word))
            draw.ellipse((4, 2, 12, 14), fill=(60 + tone * 7 % 170, 60 + tone * 13 % 170, 60 + tone * 29 % 170))
        else:
            draw.rectangle((3, 3, 12, 12), fill=PLAIN_ITEMS.get(word, "#8d9a80"), outline="black")
        return picture

    # -- pointers ----------------------------------------------------------
    def pointers(self, folder: Path) -> dict[str, str]:
        """Writes the mouse pointers to files; tells them as Tk wants them."""
        found = {}
        folder.mkdir(parents=True, exist_ok=True)
        for name, (item, mirrored, spot) in POINTERS.items():
            source = self.assets.image("item/" + item)
            if source is None:
                if name in SYSTEM_POINTERS:
                    found[name] = SYSTEM_POINTERS[name]
                    continue
                source, spot = _hand(), (5, 0)
            elif source.size != (16, 16):
                source = source.resize((16, 16), Image.NEAREST)
            if mirrored and self.assets.image("item/" + item) is not None:
                source = source.transpose(Image.FLIP_LEFT_RIGHT)
            source = _outlined(source)
            path = folder / f"{name}.cur"
            try:
                path.write_bytes(cursor_file(source, (spot[0] * 2, spot[1] * 2)))
            except OSError:
                continue
            found[name] = "{@" + path.as_posix() + "}"
        return found


def _hand() -> Image.Image:
    rows = ("....##..........", "...#@@#.........", "...#@@#.........", "...#@@#.........", "...#@@###.......",
            "...#@@#@@###....", ".###@@#@@#@@##..", "#@@#@@@@@@@@#@#.", "#@@@@@@@@@@@@@#.", ".#@@@@@@@@@@@@#.",
            "..#@@@@@@@@@@@#.", "..#@@@@@@@@@@#..", "...#@@@@@@@@@#..", "....#@@@@@@@#...", "....#########...",
            "................")
    picture = Image.new("RGBA", (16, 16))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                picture.putpixel((x, y), (0, 0, 0, 255) if c == "#" else (245, 245, 240, 255))
    return picture


def _outlined(source: Image.Image) -> Image.Image:
    """Twice as big, with a thin light edge so it shows on dark ground."""
    big = np.asarray(source.resize((32, 32), Image.NEAREST)).copy()
    solid = big[..., 3] > 60
    near = np.zeros_like(solid)
    near[1:] |= solid[:-1]
    near[:-1] |= solid[1:]
    near[:, 1:] |= solid[:, :-1]
    near[:, :-1] |= solid[:, 1:]
    big[near & ~solid] = (255, 255, 255, 215)
    return Image.fromarray(big, "RGBA")


def cursor_file(picture: Image.Image, spot: tuple) -> bytes:
    """A picture as a Windows ``.cur`` file."""
    w, h = picture.size
    pixels = np.asarray(picture.convert("RGBA"))[::-1]
    colour = pixels[..., [2, 1, 0, 3]].tobytes()
    row = (w + 31) // 32 * 4
    mask = b"".join(np.packbits(line[:, 3] < 60).tobytes().ljust(row, b"\0") for line in pixels)
    body = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(colour) + len(mask), 0, 0, 0, 0) + colour + mask
    out = io.BytesIO()
    out.write(struct.pack("<HHH", 0, 2, 1))
    out.write(struct.pack("<BBBBHHII", w, h, 0, 0, *spot, len(body), 22))
    out.write(body)
    return out.getvalue()

