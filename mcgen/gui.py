"""The window: choices on the left, the structure in three dimensions on the right.

Everything that can be pressed is a picture drawn by :mod:`mcgen.skin`.  The
variables hold keys that never change with the language.  Structures, previews
and thumbnails are made in threads of their own, so the window never waits.
"""

from __future__ import annotations

import gc
import hashlib
import queue
import random
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from PIL import Image, ImageTk

from . import sounds
from .assets import Assets, find_jars, words
from .aloft import HOVER
from .animals import ANIMALS
from .blocks import State
from .events import EVENTS
from .gadgets import GADGETS
from .generator import (gadgets_fit, KINDS, RANDOM, SIZES, WEARS, Config, Structure, files, generate, give_command, needs, place_command, suited,
                        world_folders)
from .i18n import LANGUAGES, tr
from .kinds import AGEING, CELLARS, ERAS, GROUPS, ORDER, SHOWN, STANDING, TAB_OF, TABS, THEMES, WORKING
from .lairs import LAIRS
from .paths import app_data_dir, find_game_dir, load_json, save_json, settings_path, structure_name, system_language, worlds
from .render import Mesh
from .skin import GOLD, GREEN, MUTED, TEXT, Skin
from .styles import STYLES

BG, PANEL, DARK, EDGE = "#262a24", "#30352d", "#171a16", "#4a5145"
YAW, PITCH = -35, 30
SIZE_ICONS = {"small": "cubes:1", "medium": "cubes:2", "large": "cubes:3"}
WEAR_ICONS = {"new": "block:stone_bricks", "overgrown": "block:mossy_stone_bricks", "ruined": "block:cracked_stone_bricks"}
STAND_ICONS = {"ground": "block:grass_block", "island": "block:end_stone", "air": "item:feather"}
YES_NO = {"yes": "gui:pending_invite/accept", "no": "gui:pending_invite/reject"}
DIE = "block:mcgen_die"
LOGO = "block:structure_block[mode=load]"
TAB_ICONS = {"buildings": "block:bricks", "cities": "item:filled_map", "vehicles": "item:minecart", "water": "item:water_bucket", "crops": "item:wheat", "nature": "block:grass_block",
             "decor": "item:painting", "machines": "item:redstone", "animals": "item:cow_spawn_egg", "monsters": "block:spawner"}
ERA_ICONS = {"medieval": "item:bread", "sword": "item:iron_sword", "elves": "item:bow", "dwarves": "item:iron_pickaxe", "clouds": "item:feather",
             "necropolis": "block:bone_block[axis=y]",
             "inferno": "item:blaze_powder", "orcs": "item:leather", "marsh": "item:slime_ball", "arabia": "item:spyglass",
             "ancient": "block:chiseled_sandstone", "orient": "block:cherry_leaves", "viking": "item:iron_axe",
             "pirate": "item:filled_map", "west": "item:lead", "fairy": "block:red_mushroom_block", "gothic": "block:carved_pumpkin[facing=south]",
             "steam": "block:waxed_copper_bulb[lit=true]", "diesel": "block:blast_furnace[facing=south,lit=true]", "modern": "block:light_blue_stained_glass", "cyber": "item:end_crystal",
             "solar": "block:azalea", "wasteland": "item:bone", "future": "item:nether_star",
             "alien": "block:sculk_shrieker[can_summon=false,shrieking=false]", "swarm": "item:honeycomb", "living": "item:spider_eye", "whispers": "item:echo_shard", "spores": "block:brown_mushroom_block",
             "arcane": "item:amethyst_shard", "dreams": "block:pink_wool", "elements": "item:fire_charge"}
THEME_ICONS = {"roads": "item:minecart", "trails": "item:saddle", "waves": "item:oak_boat", "enchanted": "item:enchanted_book", "engines": "block:furnace[facing=south,lit=true]", "fleet": "item:nether_star",
               "ports": "item:fishing_rod", "depths": "item:tropical_fish", "sunken": "item:nautilus_shell", "steel": "block:iron_block",
               "fields": "item:wheat", "spells": "item:nether_wart", "harvest": "block:glass",
               "wilds": "block:oak_leaves", "peaks": "block:stone", "marvels": "block:amethyst_block",
               "parks": "item:poppy", "toys": "block:slime_block", "relics": "item:iron_sword", "sorcery": "item:ender_pearl", "gloom": "block:carved_pumpkin[facing=south]", "tomorrow": "block:sea_lantern",
               "workshop": "item:repeater", "games": "block:target"}
TAB_THEMES = {"buildings": ERAS, **{tab: tuple(themes) for tab, themes in THEMES.items()}}         # the buttons below a tab's name
GENRES = {"steam": "Steampunk", "diesel": "Dieselpunk", "cyber": "Cyberpunk", "solar": "Solarpunk"}
GADGET_ICONS = {"gate": "item:iron_door", "lights": "block:glowstone", "fire": "item:campfire", "xray": "block:glass", "paint": "item:brush", "bloom": "block:cherry_leaves",
                "grow": "item:bone_meal", "guests": "item:carrot_on_a_stick", "raid": "item:crossbow_standby", "alarm": "item:bell", "treasure": "block:chest", "feast": "item:cooked_beef",
                "scare": "block:jack_o_lantern[facing=south]", "salvo": "block:tnt", "launch": "item:elytra",
                "no": "item:barrier", "heal": "item:golden_apple", "speed": "item:sugar", "jump": "item:rabbit_foot", "night_eyes": "item:golden_carrot",
                "gills": "item:pufferfish", "unseen": "item:fermented_spider_eye", "float": "item:phantom_membrane", "day_night": "item:clock_00",
                "weather": "item:water_bucket", "fireworks": "item:firework_rocket", "gift": "item:emerald", "music": "item:music_disc_cat",
                "guard": "item:iron_golem_spawn_egg"}
DEFAULTS = {**dict.fromkeys(("kind", "mob", "biome", "size", "wear", "loot", "redstone", "cellar", "stand"), RANDOM),
            "group": ERAS[0], "gadget": "no"}        # the village, without commands
LIVING = {"animals": ("habitat", ANIMALS), "monsters": ("spawner", LAIRS)}         # tabs of creatures, not of things


def resource(name: str) -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / name


class Tip:
    """A word shown while the mouse rests on something that has only a picture."""

    def __init__(self, app: "App", widget, words_: str):
        self.app, self.widget, self.words, self.window, self.job = app, widget, words_, None, None
        widget.bind("<Enter>", self._wait, add="+")
        for event in ("<Leave>", "<Button>", "<Destroy>"):
            widget.bind(event, self._hide, add="+")

    def _wait(self, _event):
        self._hide()
        if self.words:
            self.job = self.widget.after(250, self._show)

    def _show(self):
        self.job = None
        self.window = tk.Toplevel(self.widget, bg="#2b0a55")
        self.window.overrideredirect(True)
        self.window.attributes("-topmost", True)
        self.picture = ImageTk.PhotoImage(self.app.skin.text(self.words, scale=self.app.px))
        tk.Label(self.window, image=self.picture, bg="#130a1c", bd=0, padx=8, pady=4).pack(padx=2, pady=2)
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.window.geometry(f"+{min(x, self.widget.winfo_screenwidth() - self.picture.width() - 24)}+{y}")

    def _hide(self, _event=None):
        if self.job:
            self.widget.after_cancel(self.job)
            self.job = None
        if self.window:
            self.window.destroy()
            self.window = None


class Words(tk.Label):
    """A line in the font of the game."""

    def __init__(self, master, app: "App", words_: str = "", colour: str = TEXT, bg: str = BG, scale: int = 0):
        super().__init__(master, bg=bg, bd=0)
        self.app, self.colour, self.scale = app, colour, scale or app.px
        self.say(words_)

    def say(self, words_: str, colour: str = ""):
        self.words = words_
        self.picture = ImageTk.PhotoImage(self.app.skin.text(words_ or " ", colour or self.colour, self.scale))
        self.configure(image=self.picture)


class Button(tk.Canvas):
    """A button of the game with an icon, a word or both."""

    def __init__(self, master, app: "App", command, words_: str = "", icon: str = "", tip: str = "", side: int = 0,
                 wide: int = 0, high: int = 0, main: bool = False, bg: str = BG, pointer: str = "click", stacked: bool = False):
        self.stacked = stacked                             # the icon over the word
        self.app, self.command, self.words, self.icon, self.main = app, command, words_, icon, main
        self.side = side or app.u(24)
        self.chosen, self.enabled, self.over, self.pointer = False, True, False, pointer
        self.picture_ = None                               # a picture of its own instead of an icon
        letters = app.skin.text(words_, scale=app.px).width if words_ else 0
        self.need = letters + (self.side + app.u(6) if icon and not stacked else 0) + app.u(4)
        wide = wide or letters + (self.side + app.u(6) if icon else 0) + app.u(16 if words_ else 8)
        high = high or max(app.u(32), self.side + app.u(8))
        super().__init__(master, width=wide, height=high, bg=bg, bd=0, highlightthickness=0,
                         cursor=app.pointer(pointer))
        self.wide, self.high = wide, high
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<Button-1>", self._press)
        if tip:
            Tip(app, self, tip)
        self.draw()

    def _hover(self, on: bool):
        self.over = on
        self.draw()

    def _press(self, _event):
        if self.enabled:
            self.app.click(.85 if self.main else 1.0)
            self.command()

    def choose(self, on: bool):
        if on != self.chosen:
            self.chosen = on
            self.draw()

    def enable(self, on: bool):
        if on != self.enabled:
            self.enabled = on
            self.configure(cursor=self.app.pointer(self.pointer if on else "no"))
            self.draw()

    def show(self, picture: Image.Image):
        self.picture_ = picture
        self.draw()

    def resize(self, wide: int, high: int):
        self.wide, self.high = wide, high
        if not self.words:
            self.side = max(8, int(min(wide, high) * .8) // 8 * 8)
        self.configure(width=wide, height=high)
        self.draw()

    def draw(self):
        skin, app = self.app.skin, self.app
        look = "off" if not self.enabled else ("main" if self.main else "on" if self.chosen else "")
        if self.over and self.enabled:
            look = "main_hover" if look in ("main", "on") else "hover"
        face = skin.button(self.wide, self.high, look, app.px).copy()
        letters = skin.text(self.words, TEXT if self.enabled else "#8a8a8a", app.px) if self.words else None
        edge = 3 * app.px + 1                              # the frame, which no picture may touch
        box = skin.text("Hy", TEXT, app.px).getbbox() if self.stacked and letters else None
        if box:
            letters = letters.crop((0, box[1], letters.width, box[3]))
        room = max(8, min(self.wide, self.high - (letters.height + app.u(3) if box else 0)) - 2 * edge)
        own = self.picture_
        if own and own.width == own.height != room:
            own = own.resize((room, room), Image.LANCZOS)
        picture = own or (skin.icon(self.icon, min(room, self.side)) if self.icon else None)
        total = (picture.width if picture else 0) + (letters.width if letters else 0) + \
            (app.u(6) if picture and letters else 0)
        x = (self.wide - total) // 2
        if picture and not self.enabled:
            picture = picture.copy()
            picture.putalpha(picture.getchannel("A").point(lambda v: v // 4))
        if self.stacked and picture and letters:
            top = (self.high - picture.height - letters.height - app.u(3)) // 2
            face.alpha_composite(picture, (max(0, (self.wide - picture.width) // 2), max(0, top)))
            face.alpha_composite(letters, (max(0, (self.wide - letters.width) // 2), max(0, top + picture.height + app.u(3))))
            picture = letters = None
        if picture:
            face.alpha_composite(picture, (max(0, x), max(0, (self.high - picture.height) // 2)))
            x += picture.width + app.u(6)
        if letters:
            face.alpha_composite(letters, (max(0, x), max(0, (self.high - letters.height) // 2)))
        self.photo = ImageTk.PhotoImage(face)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self.photo)


class Slider(tk.Canvas):
    """A slider of the game; ``change`` gets the value at every move."""

    def __init__(self, master, app: "App", change, low: int, high: int, value: int, wide: int, pointer: str,
                 label=str, bg: str = BG):
        self.app, self.change, self.low, self.top, self.value, self.label = app, change, low, high, value, label
        self.wide, self.high = wide, app.u(28)
        super().__init__(master, width=wide, height=self.high, bg=bg, bd=0, highlightthickness=0,
                         cursor=app.pointer(pointer))
        self.bind("<Button-1>", self._drag)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<MouseWheel>", lambda e: self._move(self.value + (1 if e.delta > 0 else -1)))
        self.draw()

    def _drag(self, event):
        knob = self.app.u(8)
        share = (event.x - knob / 2) / max(1, self.wide - knob)
        self._move(round(self.low + share * (self.top - self.low)))

    def _move(self, value: int):
        value = max(self.low, min(self.top, value))
        if value != self.value:
            self.value = value
            self.draw()
            self.change(value)

    def range(self, low: int, high: int, value: int):
        self.low, self.top, self.value = low, high, value
        self.draw()

    def draw(self):
        app, knob = self.app, self.app.u(8)
        face = app.skin.button(self.wide, self.high, "off", app.px).copy()
        share = (self.value - self.low) / max(1, self.top - self.low)
        face.alpha_composite(app.skin.button(knob, self.high, "main", app.px), (int(share * (self.wide - knob)), 0))
        letters = app.skin.text(self.label(self.value), scale=app.px)
        face.alpha_composite(letters, (max(0, (self.wide - letters.width) // 2), (self.high - letters.height) // 2))
        self.photo = ImageTk.PhotoImage(face)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=self.photo)


class Grid(tk.Frame):
    """Buttons in full rows: always the same number across, from one edge of the frame to the other."""

    def __init__(self, master, across: int, gap: int, high: float = 1, bg: str = PANEL):
        super().__init__(master, bg=bg)
        self.most, self.tall, self.stacked, self.lead = across, high, False, 0
        self.across, self.gap, self.high, self.items, self.side = across, gap, high, [], 0
        self.app_u = lambda n: round(n * high / 60)        # tabs shrink from 60 units
        self.bind("<Configure>", lambda e: self.lay(e.width))

    def add(self, button: Button) -> Button:
        n = len(self.items)
        self.items.append(button)
        self.stacked |= button.stacked
        button.grid(row=n // self.across, column=n % self.across, padx=(0, self.gap if (n + 1) % self.across else 0), pady=(0, self.gap))
        return button

    def _fit(self, wide: int):
        """Words are never cut: fewer buttons across, still in full rows, when the longest one does not fit."""
        need = max((b.need for b in self.items if b.words), default=0)
        many, across = len(self.items), self.most
        while across > 1 and (wide + self.gap) // across - self.gap < need:
            across = next(n for n in range(across - 1, 0, -1) if many % n == 0 or many % n == 1)
        if across != self.across:
            self.across, self.side = across, 0
            self.lead = int(across > 1 and many % across == 1)     # the first one takes a whole row
            if self.stacked:                               # little room: icons beside the words
                self.high = self.app_u(34) if across < 4 else self.tall
                for button in self.items:
                    button.stacked = across >= 4
            for n, button in enumerate(self.items):
                n += self.lead * (across - 1) if n else 0
                button.grid(row=n // across, column=n % across, columnspan=across if self.lead and not n else 1)
                last = n % across == across - 1 or self.lead and not n
                button.grid(row=n // across, column=n % across, columnspan=across if self.lead and not n else 1, padx=(0, 0 if last else self.gap))

    def lay(self, wide: int):
        """``high`` is a share of the width, or a height of its own when over 4."""
        self._fit(wide)
        across, gap = self.across, self.gap
        side = (wide + gap) // across - gap
        if wide != self.side and side > 8:
            self.side = wide
            ends = [(wide + gap) * n // across for n in range(across + 1)]      # what is left over goes among the columns
            for n, button in enumerate(self.items):
                n += self.lead * (across - 1) if n else 0
                room = wide if self.lead and not n else ends[n % across + 1] - ends[n % across] - gap
                button.resize(room, int(self.high) if self.high > 4 else round(side * self.high))


class ScrollFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG)
        window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width))
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._wheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

    def _wheel(self, event):
        if self.winfo_exists() and self.inner.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(int(-event.delta / 120), "units")


def dark_title(window) -> None:
    """The window's title bar in the colours of the program (Windows 10 and up)."""
    try:
        import ctypes
        window.update_idletasks()
        handle = ctypes.windll.user32.GetParent(window.winfo_id())
        dark, colour = ctypes.c_int(1), ctypes.c_int(int(DARK[5:7] + DARK[3:5] + DARK[1:3], 16))
        for key, value in ((20, dark), (35, colour)):
            ctypes.windll.dwmapi.DwmSetWindowAttribute(handle, key, ctypes.byref(value), 4)
    except (ImportError, AttributeError, OSError):
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.settings = load_json(settings_path(), {})
        self.language = self.settings.get("language")
        if self.language not in LANGUAGES:
            self.language = system_language()
        self.px = max(1, round(self.winfo_fpixels("1i") / 96 * 2))     # screen pixels for one of the game
        self.game = find_game_dir()
        jars = find_jars(self.game)
        self.assets = Assets(jars[0] if jars else None)
        self.skin = Skin(self.assets)
        self.pointers = self.skin.pointers(app_data_dir() / "pointers")
        self.lock = self.skin.lock                       # the models are read by one thread at a time
        # What was saved on purpose comes back whole; otherwise every start is in the village, without commands.
        self.choices = self._saved_choices() or self._sound_choices(
            {**self.settings.get("last", {}), **{k: DEFAULTS[k] for k in ("group", "kind", "mob", "gadget")}}) or dict(DEFAULTS)
        self._sort_out()
        self.structure: Structure | None = None
        self.mesh: Mesh | None = None
        self.view = [YAW, PITCH, 1.0]
        self.layer: int | None = None
        self.busy, self.named, self.serial = False, "", 0
        self.answers: queue.Queue = queue.Queue()
        self.orders: queue.Queue = queue.Queue()
        self.thumbnails: dict[str, Image.Image] = {}
        self.world: Path | None = None
        self.words = {code: {} for code in LANGUAGES}

        self.title(tr(self.language, "app_title"))
        self.configure(bg=BG, cursor=self.pointer("arrow"))
        self._set_icon()
        self._style()
        self._place()
        dark_title(self)
        self._pick_world()
        self._build()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda e: self.close())
        gc.disable()                       # a picture of Tk must not be thrown away by another thread: that one would wait for the window
        self.after(2000, self._tidy)
        threading.Thread(target=self._draw_orders, daemon=True).start()
        threading.Thread(target=self._make_thumbnails, daemon=True).start()
        self.after(40, self._poll)

    def _tidy(self):
        gc.collect(1)
        self.after(2000, self._tidy)

    @staticmethod
    def _sound_choices(kept) -> dict | None:
        """Choices read from the disk, if this program still knows them all."""
        if not isinstance(kept, dict) or not kept:
            return None
        choices = {k: str(kept.get(k, v)) for k, v in DEFAULTS.items()}
        return None if Config(**choices).errors() else choices

    def _saved_choices(self) -> dict | None:
        return self._sound_choices(self.settings.get("saved"))

    def _sort_out(self):
        """Makes the choices agree with each other."""
        c = self.choices
        if c["kind"] in KINDS and c["kind"] not in SHOWN.get(c["group"], ()):
            c["group"] = KINDS[c["kind"]].group
        elif c["group"] not in (*GROUPS, *SHOWN):
            c["group"] = ERAS[0]
        self.last = {c["group"]: (c["kind"], c["mob"])}                    # what was chosen in every tab
        self.theme = {tab: keys[0] for tab, keys in TAB_THEMES.items()}    # what was open in every tab
        if self._tab() in self.theme:
            self.theme[self._tab()] = c["group"]

    def _tab(self) -> str:
        """The tab that holds the chosen group."""
        group = self.choices["group"]
        return "buildings" if group in ERAS else TAB_OF.get(group, group)

    # -- small helpers -----------------------------------------------------
    def u(self, n: int) -> int:
        """Sizes for a screen of 96 dots to the inch, on this one."""
        return n * self.px // 2

    def tr(self, key: str) -> str:
        return tr(self.language, key)

    def pointer(self, name: str) -> str:
        return self.pointers.get(name) or self.pointers.get("click" if name != "arrow" else "arrow", "")

    def volume(self) -> int:
        return self.settings.get("volume", 25) if self.settings.get("sound", True) else 0

    def click(self, pitch: float = 1.0):
        sounds.play(self.volume(), pitch)

    def remember(self):
        self.settings.update(language=self.language, last=self.choices)
        try:
            save_json(settings_path(), self.settings)
        except OSError:
            pass

    def _set_icon(self):
        if self.assets.zip:                # the block that loads structures, from the player's own game
            self.icons = [ImageTk.PhotoImage(self.skin.icon(LOGO, side)) for side in (256, 64, 48, 32, 24, 16)]
            self.iconphoto(True, *self.icons)
            return
        try:
            if sys.platform == "win32":
                self.iconbitmap(default=str(resource("icon.ico")))
            else:
                self.iconphoto(True, tk.PhotoImage(file=str(resource("icon.png"))))
        except tk.TclError:
            pass

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TScrollbar", background=EDGE, troughcolor=DARK, arrowcolor=TEXT, bordercolor=DARK,
                        lightcolor=EDGE, darkcolor=EDGE, gripcount=0, arrowsize=self.u(14))
        style.map("TScrollbar", background=[("disabled", BG), ("active", "#6b7563")])

    def _place(self):
        w, h = self.winfo_screenwidth(), self.winfo_screenheight()
        wide, high = min(self.u(1500), int(w * .92)), min(self.u(950), int(h * .88))
        self.geometry(f"{wide}x{high}+{(w - wide) // 2}+{max(0, (h - high) // 3)}")
        self.minsize(min(self.u(1080), wide), min(self.u(680), high))
        try:
            self.state("zoomed")
        except tk.TclError:
            pass

    # -- the window --------------------------------------------------------
    def _build(self):
        for child in self.winfo_children():
            child.destroy()
        self.title(self.tr("app_title"))
        u = self.u
        self._header()
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=u(12), pady=(u(8), u(12)))
        body.columnconfigure(0, weight=1, uniform="body")
        body.columnconfigure(1, weight=1, uniform="body")
        body.rowconfigure(0, weight=1)
        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, u(12)))
        row = tk.Frame(left, bg=BG)
        row.pack(side="bottom", pady=(u(10), 0))
        self.generate_button = Button(row, self, self.start, self.tr("generate"), "item:diamond_pickaxe",
                                      wide=u(320), high=u(48), side=u(32), main=True, pointer="build")
        self.generate_button.pack(side="left", padx=(0, u(8)))
        self.keep_button, self.recall_button, self.restore_button = (
            Button(row, self, command, icon=icon, tip=self.tr(tip), side=u(32), wide=u(48), high=u(48), pointer=pointer)
            for command, icon, tip, pointer in ((self._keep, "item:writable_book", "keep", "save"),
                                                (self._recall, "item:knowledge_book", "recall", "click"),
                                                (lambda: self._take_choices(DEFAULTS), "gui:restore", "restore", "click")))
        for button in (self.keep_button, self.recall_button, self.restore_button):
            button.pack(side="left", padx=(0, u(4)))
        self.generate_button.enable(not self.busy)
        scroll = ScrollFrame(left)
        scroll.pack(fill="both", expand=True)
        self._choices(scroll.inner)
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        self._saving(right)
        self._facts(right)
        self._preview(right)
        self._refresh()

    def logo(self, side: int) -> Image.Image:
        if self.assets.zip:
            return self.skin.icon(LOGO, side)
        return Image.open(resource("icon.png")).convert("RGBA").resize((side, side), Image.LANCZOS)

    def _header(self):
        u = self.u
        header = tk.Canvas(self, height=u(56), bg=DARK, bd=0, highlightthickness=0)
        header.pack(fill="x")

        def paint(event):
            wall = self.skin.backdrop(event.width, u(56), "block/deepslate_tiles", self.px, .62).convert("RGBA")
            name = self.skin.text("MCgen", GREEN, self.px * 2)
            wall.alpha_composite(self.logo(u(44)), (u(12), u(6)))
            wall.alpha_composite(name, (u(68), u(6)))
            wall.alpha_composite(self.skin.text(self.tr("subtitle"), TEXT, self.px), (u(84) + name.width, u(18)))
            self.header_photo = ImageTk.PhotoImage(wall)
            header.delete("wall")
            header.create_image(0, 0, anchor="nw", image=self.header_photo, tags="wall")
            header.tag_lower("wall")
        header.bind("<Configure>", paint)
        tools = tk.Frame(header, bg=DARK)
        tools.place(relx=1, rely=.5, anchor="e", x=-u(12))
        self.speaker = Button(tools, self, self._sound, icon="block:note_block", bg=DARK, high=u(28), side=u(20),
                              tip=self.tr("sound_on" if self.settings.get("sound", True) else "sound_off"))
        self.speaker.choose(self.settings.get("sound", True))
        self.speaker.pack(side="left")
        self.volume_slider = Slider(tools, self, self._volume, 0, 20, self.settings.get("volume", 25) // 5, u(110),
                                    "volume", lambda v: f"{v * 5}%", DARK)
        self.volume_slider.pack(side="left", padx=(0, u(14)))
        self.volume_slider.bind("<ButtonRelease-1>", lambda e: (self.click(), self.remember()))
        for code, name in LANGUAGES.items():
            flag = self.skin.flag(code, self.px)
            button = Button(tools, self, lambda c=code: self._language(c), tip=name, wide=flag.width + u(14), high=flag.height + u(14), bg=DARK)
            button.show(flag)
            button.choose(code == self.language)
            button.pack(side="left", padx=(0, u(4)))

    def _section(self, parent, key: str) -> tuple[tk.Frame, Words]:
        u = self.u
        box = tk.Frame(parent, bg=PANEL, highlightthickness=u(2), highlightbackground=EDGE)
        box.pack(fill="x", pady=(0, u(10)), padx=(0, u(6)))
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", padx=u(10), pady=(u(8), u(4)))
        Words(head, self, self.tr(key), GOLD, PANEL).pack(side="left")
        chosen = Words(head, self, "", TEXT, PANEL)
        chosen.pack(side="left", padx=(u(8), 0))
        return box, chosen

    def _choices(self, parent):
        u = self.u
        self.buttons: dict[tuple, Button] = {}
        self.tabs = Grid(parent, 5, u(4), u(60), BG)
        self.tabs.pack(fill="x", padx=(0, u(6)), pady=(0, u(6)))
        for key in TABS:
            self.buttons["tab", key] = self.tabs.add(Button(
                self.tabs, self, lambda k=key: self._choose_group(self.theme.get(k, k)), self.tr(key),
                TAB_ICONS[key], side=u(24), wide=u(108), high=u(60), stacked=True))
        self.gallery = tk.Frame(parent, bg=BG)
        self.gallery.pack(fill="x")
        self._fill_gallery()
        box, self.biome_word = self._section(parent, "biome")
        grid = Grid(box, 15, u(3))
        grid.pack(fill="x", padx=u(8), pady=(0, u(6)))
        for key in (RANDOM, *STYLES):
            self.buttons["biome", key] = grid.add(Button(
                grid, self, lambda k=key: self._choose("biome", k), icon=DIE if key == RANDOM else "block:" +
                STYLES[key].icon, tip=self.tr(key), side=u(32), wide=u(36), high=u(36), bg=PANEL))
        self.gadget_box, self.gadget_word = self._section(parent, "gadget")
        grid = Grid(self.gadget_box, 15, u(3))
        grid.pack(fill="x", padx=u(8), pady=(0, u(6)))
        for key in (RANDOM, "no", *GADGETS, *EVENTS):
            self.buttons["gadget", key] = grid.add(Button(
                grid, self, lambda k=key: self._choose("gadget", k), icon=DIE if key == RANDOM else GADGET_ICONS[key],
                tip=self.tr("gadget_" + key if key != RANDOM else key), side=u(32), wide=u(36), high=u(36), bg=PANEL))
        box, _ = self._section(parent, "options")
        self.option_box = box
        grid = tk.Frame(box, bg=PANEL)
        grid.pack(fill="x", padx=u(8), pady=(0, u(8)))
        grid.columnconfigure(2, weight=1)
        rows = (("size", "item:spyglass", {k: SIZE_ICONS[k] for k in SIZES}),
                ("wear", "item:brush", {k: WEAR_ICONS[k] for k in WEARS}), ("stand", "item:elytra", STAND_ICONS),
                ("redstone", "item:redstone", YES_NO), ("loot", "block:chest", YES_NO), ("cellar", "block:ladder[facing=south]", YES_NO))
        self.rows: dict[str, list] = {}
        for r, (what, icon, options) in enumerate(rows):
            sign = ImageTk.PhotoImage(self.skin.icon(icon, u(24)))
            label = tk.Label(grid, image=sign, bg=PANEL, bd=0)
            label.photo = sign
            label.grid(row=r, column=0, pady=u(2))
            name = Words(grid, self, self.tr(what), TEXT, PANEL)
            name.grid(row=r, column=1, sticky="w", padx=(u(8), u(14)))
            line = tk.Frame(grid, bg=PANEL)
            line.grid(row=r, column=2, sticky="w")
            self.rows[what] = [label, name, line]
            for key, picture in {RANDOM: DIE, **options}.items():
                button = Button(line, self, lambda w=what, k=key: self._choose(w, k), "" if key == RANDOM else self.tr(key),
                                picture, tip=self.tr(key) if key == RANDOM else "", side=u(20 if key == RANDOM else 16), high=u(30), bg=PANEL)
                button.pack(side="left", padx=(0, u(4)))
                button.full = picture
                self.buttons[what, key] = button
        # one width for all, the same in every language
        self.option_word = max(self.skin.text(tr(code, key), scale=self.px).width for code in LANGUAGES for _, _, options in rows for key in options)
        grid.bind("<Configure>", lambda e: self._fit_options(e.width))

    def _fit_options(self, room: int):
        """Where the window is narrow a name goes over its buttons, and these may lose their pictures."""
        u, frame = self.u, self.u(12)
        names = max(name.winfo_reqwidth() for _, name, _ in self.rows.values())
        room -= self.buttons["size", RANDOM].wide + u(12)              # the die and the gaps
        full = self.option_word + self.buttons["size", "small"].side + u(6) + frame
        beside = (room - names - u(40)) // 3 >= full
        pictures = beside or room // 3 >= full
        wide, rest = divmod(room - (names + u(40) if beside else 0), 3)
        grid = self.rows["size"][0].master
        grid.columnconfigure(0, minsize=u(24)), grid.columnconfigure(1, minsize=names + u(16) if beside else 0)     # the same when rows are hidden
        for r, (label, name, line) in enumerate(self.rows.values()):
            hidden = not name.grid_info()
            label.grid_configure(row=2 * r, sticky="" if beside else "w")
            name.grid_configure(row=2 * r, padx=(u(6), u(10)))
            line.grid_configure(row=2 * r + (not beside), column=2 if beside else 0, columnspan=1 if beside else 3)
            if hidden:                     # a row that is hidden stays so
                label.grid_remove(), name.grid_remove(), line.grid_remove()
            die, *others = line.winfo_children()
            die.pack_configure(padx=(0, u(4) + rest))
            others[-1].pack_configure(padx=0)
            for button in others:
                if (button.wide != wide or bool(button.icon) != pictures):
                    button.icon = button.full if pictures else ""
                    button.resize(wide, button.high)

    def _fill_gallery(self):
        """What can be made in the chosen tab."""
        u, group, tab = self.u, self.choices["group"], self._tab()
        for child in self.gallery.winfo_children():
            child.destroy()
        for key in [k for k in self.buttons if k[0] in ("group", "kind", "mob")]:
            del self.buttons[key]
        box, self.kind_word = self._section(self.gallery, tab)
        if themes := TAB_THEMES.get(tab):
            eras = Grid(box, {4: 2, 2: 2}.get(len(themes), 3), u(4), u(27))
            eras.pack(fill="x", padx=u(8), pady=(0, u(4)))
            if tab == "buildings":         # with the die the rows are full
                eras.add(Button(eras, self, lambda: self._choose_group(random.choice(themes)), self.tr(RANDOM), DIE, side=u(20), wide=u(108), high=u(27), bg=PANEL))
            for key in themes:
                self.buttons["group", key] = eras.add(Button(
                    eras, self, lambda k=key: self._choose_group(k), self.tr(key), {**ERA_ICONS, **THEME_ICONS}[key], GENRES.get(key, ""), side=u(20), wide=u(108), high=u(27), bg=PANEL))
        if group in LIVING:
            grid = Grid(box, 16 if group == "monsters" else 15, u(3))
            for key in (RANDOM, *LIVING[group][1]):
                self.buttons["mob", key] = grid.add(Button(
                    grid, self, lambda k=key: self._choose_mob(k), icon=DIE if key == RANDOM else {"spider_jockey": "item:spider_eye", "chicken_jockey": "item:egg", "baby_zombie": "item:rotten_flesh", "charged_creeper": "item:gunpowder"}.get(key, f"item:{key}_spawn_egg"),
                    tip=self.tr(key), side=u(32), wide=u(36), high=u(36), bg=PANEL))
        else:
            grid = Grid(box, 8, u(4), .94)
            for key in (RANDOM, *SHOWN.get(group, ORDER.get(group, ()))):
                button = Button(grid, self, lambda k=key: self._choose_kind(k), icon=DIE if key == RANDOM else "block:scaffolding",
                                tip=self.tr(key), side=u(40), wide=u(60), high=u(56), bg=PANEL)
                if key in self.thumbnails:
                    button.show(self.thumbnails[key])
                self.buttons["kind", key] = grid.add(button)
        grid.pack(fill="x", padx=u(8), pady=(0, u(6)))

    def _preview(self, parent):
        u = self.u
        box = tk.Frame(parent, bg=PANEL, highlightthickness=u(2), highlightbackground=EDGE)
        box.pack(fill="both", expand=True)
        tools = tk.Frame(box, bg=PANEL)
        tools.pack(side="bottom", fill="x", padx=u(8), pady=u(8))
        for icon, tip, way in (("gui:widget/page_backward", "turn_left", 45), ("gui:widget/page_forward", "turn_right", -45)):
            Button(tools, self, lambda w=way: self._turn(w), icon=icon, tip=self.tr(tip), bg=PANEL, pointer="turn").pack(
                side="left", padx=(0, u(4)))
        Button(tools, self, self._reset_view, icon="item:spyglass", tip=self.tr("reset_view"), bg=PANEL,
               pointer="look").pack(side="left", padx=(0, u(10)))
        self.layer_slider = Slider(tools, self, self._layer, 1, 1, 1, u(300), "layers",
                                   lambda v: f"{self.tr('layer')} {v}/{self.layer_slider_top()}" if self.structure else self.tr("layer"), PANEL)
        self.layer_slider.pack(side="left")
        self.canvas = tk.Canvas(box, bg=DARK, bd=0, highlightthickness=0, cursor=self.pointer("look"))
        self.canvas.pack(fill="both", expand=True, padx=u(8), pady=(u(8), 0))
        self.canvas.bind("<Configure>", lambda e: self.show())
        self.canvas.bind("<Button-1>", self._grab)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._let_go)
        self.canvas.bind("<MouseWheel>", self._zoom)
        self.canvas.bind("<Double-Button-1>", lambda e: self._reset_view())
        if self.structure:
            self._set_layers()

    def layer_slider_top(self) -> int:
        return self.structure.size[1] if self.structure else 1

    def _facts(self, parent):
        u = self.u
        box = tk.Frame(parent, bg=PANEL, highlightthickness=u(2), highlightbackground=EDGE)
        box.pack(side="bottom", fill="x", pady=(u(10), 0))
        self.fact = Words(box, self, "", TEXT, PANEL)
        self.fact.pack(anchor="w", padx=u(10), pady=(u(6), 0))
        self.fact2 = Words(box, self, "", MUTED, PANEL)
        self.fact2.pack(anchor="w", padx=u(10), pady=(0, u(4)))
        self.materials = tk.Frame(box, bg=PANEL, height=u(40))
        self.materials.pack(fill="x", padx=u(10), pady=(0, u(8)))
        self._show_facts()

    def _saving(self, parent):
        u = self.u
        box = tk.Frame(parent, bg=BG)
        box.pack(side="bottom", fill="x", pady=(u(10), 0))
        Words(box, self, self.tr("world"), GOLD).pack(side="left")
        self.world_button = Button(box, self, self._world_menu, self._world_name(), "item:filled_map", high=u(40),
                                   pointer="world")
        self.world_button.pack(side="left", padx=(u(6), u(12)))
        Words(box, self, self.tr("name"), GOLD).pack(side="left")
        self.save_button = Button(box, self, self.save, self.tr("save"), "block:structure_block[mode=save]", high=u(40),
                                  main=True, pointer="save")
        self.save_button.pack(side="right")
        self.save_button.enable(self.structure is not None)
        self.name = getattr(self, "name", None) or tk.StringVar()
        entry = tk.Entry(box, textvariable=self.name, bg="black", fg=TEXT, insertbackground=TEXT, relief="flat",
                         font=("Consolas", 12), highlightthickness=u(2), highlightbackground="#a0a0a0",
                         highlightcolor="white", cursor=self.pointer("write"), selectbackground="#4c8a2c")
        entry.pack(side="left", fill="x", expand=True, padx=(u(6), u(10)), ipady=u(6))
        entry.bind("<Return>", lambda e: self.save())

    # -- choices -----------------------------------------------------------
    def _choose_group(self, group: str):
        if group == self.choices["group"]:
            return
        self.last[self.choices["group"]] = self.choices["kind"], self.choices["mob"]
        kind, mob = self.last.get(group, (LIVING[group][0] if group in LIVING else RANDOM, RANDOM))
        self.choices.update(group=group, kind=kind, mob=mob)
        if self._tab() in self.theme:
            self.theme[self._tab()] = group
        self._fill_gallery()
        self._refresh()

    def _choose_kind(self, key: str):
        self.choices.update(kind=key, mob=RANDOM)
        self._refresh()

    def _choose_mob(self, key: str):
        self.choices.update(kind=LIVING[self.choices["group"]][0], mob=key)
        self._refresh()

    def _choose(self, what: str, key: str):
        self.choices[what] = key
        self._refresh()

    def _choices_file(self, ask, title: str, **more) -> str:
        """The file of choices the player points at."""
        folder = app_data_dir() / "options"
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            folder = Path.home()
        return ask(parent=self, title=self.tr(title), initialdir=str(folder), defaultextension=".json",
                   filetypes=[(self.tr("choices_files"), "*.json")], **more)

    def _keep(self):
        """Writes these choices to a file; the last ones written come back at every start."""
        path = self._choices_file(filedialog.asksaveasfilename, "keep", initialfile=self.tr("choices_name"))
        if not path:
            return
        try:
            save_json(path, {"mcgen": 1, **self.choices})
        except OSError as error:
            Dialog(self, self.tr("error"), str(error))
            return
        self.settings["saved"] = dict(self.choices)
        self.remember()
        self._mark_choices()

    def _recall(self):
        path = self._choices_file(filedialog.askopenfilename, "recall")
        if not path:
            return
        given = load_json(path, None)
        choices = self._sound_choices(given) if isinstance(given, dict) and "mcgen" in given else None
        if choices:
            self._take_choices(choices)
        else:
            Dialog(self, self.tr("error"), self.tr("choices_bad"))

    def _take_choices(self, choices: dict | None):
        if choices:
            self.choices = dict(choices)
            self._sort_out()
            self._fill_gallery()
            self._refresh()

    def _mark_choices(self):
        """The book is green when what is chosen was the last to be written down."""
        self.keep_button.choose(self.choices == self._saved_choices())
        self.restore_button.enable(self.choices != DEFAULTS)

    def _refresh(self):
        group, tab = self.choices["group"], self._tab()
        fitting = suited(Config(**{**self.choices, "biome": RANDOM}))
        if self.choices["biome"] not in fitting:
            self.choices["biome"] = RANDOM
        for key in STYLES:                 # nothing is built where it makes no sense
            known = not self.assets.zip or self.assets.known(State(STYLES[key].ground)) and self.assets.known(State(STYLES[key].icon))
            self.buttons["biome", key].enable(key in fitting and known)
        for (what, key), button in self.buttons.items():
            button.choose(key == tab if what == "tab" else self.choices[what] == key)
        self.kind_word.say(self.tr(self.choices["mob" if group in LIVING else "kind"]))
        self.biome_word.say(self.tr(self.choices["biome"]))
        for key in (*GADGETS, *EVENTS):    # only what can happen there
            fits = gadgets_fit(Config(**{**self.choices, "biome": RANDOM, "gadget": key}))
            self.buttons["gadget", key].enable(fits)
            if not fits and self.choices["gadget"] == key:
                self.choices["gadget"] = "no"
                self.buttons["gadget", key].choose(False), self.buttons["gadget", "no"].choose(True)
        gadget = self.choices["gadget"]
        self.gadget_word.say(self.tr("gadget_" + gadget if gadget != RANDOM else gadget))
        (self.gadget_box.pack_forget if group == "cities" else lambda: self.gadget_box.pack(
            fill="x", pady=(0, self.u(10)), padx=(0, self.u(6)), before=self.option_box))()
        for what, groups in (("wear", AGEING), ("cellar", CELLARS), ("stand", STANDING), ("redstone", WORKING)):    # only where it means something
            for widget in self.rows[what]:
                widget.grid() if TAB_OF.get(group, group) in groups else widget.grid_remove()
        self._mark_choices()

    # -- making ------------------------------------------------------------
    def start(self):
        if self.busy:
            return
        self.busy = True
        self.remember()
        self.generate_button.enable(False)
        self.fact.say(self.tr("working"), MUTED), self.fact2.say("")
        self.canvas.configure(cursor=self.pointer("wait"))
        config = Config(**self.choices)

        def work():
            try:
                structure = generate(config, random.SystemRandom().randrange(2 ** 32))
                with self.lock:
                    mesh = Mesh(self.assets, structure.scene(), structure.style)
                self.answers.put(("made", structure, mesh))
            except Exception as error:     # noqa: BLE001 - shown in the window
                self.answers.put(("failed", str(error) or type(error).__name__))
        threading.Thread(target=work, daemon=True).start()

    def _made(self, structure: Structure, mesh: Mesh):
        self._done()
        old = self.structure.suggested_name() if self.structure else ""
        self.structure, self.mesh, self.layer = structure, mesh, None
        self.view[2] = 1.0
        if self.name.get().strip() in ("", old):
            self.name.set(structure.suggested_name())
        self.save_button.enable(True)
        self._set_layers()
        self._show_facts()
        self.show()

    def _done(self):
        self.busy = False
        gc.collect()
        self.generate_button.enable(True)
        self.canvas.configure(cursor=self.pointer("look"))

    def _set_layers(self):
        high = self.structure.size[1]
        self.layer_slider.range(1, high, high if self.layer is None else self.layer + 1)

    def _show_facts(self):
        for child in self.materials.winfo_children():
            child.destroy()
        s, u = self.structure, self.u
        if s is None:
            self.fact.say(self.tr("empty_preview" if self.assets.zip else "no_game"), MUTED), self.fact2.say("")
            return
        c = s.config
        found = s.materials()
        what = self.tr(c.mob if c.group in LIVING else c.kind)
        if c.gadget != "no":
            what += " + " + self.tr("gadget_" + c.gadget)
        self.fact.say(f"{what}, {self.tr(c.biome)}")
        self.fact2.say(f"{s.size[0]}×{s.size[1]}×{s.size[2]}  {self.tr('blocks')}: {sum(found.values())}", MUTED)
        room = max(4, (self.winfo_width() // 2 - u(60)) // u(64))
        for name, many in found.most_common(room if self.winfo_width() > 200 else 12):
            cell = tk.Frame(self.materials, bg=PANEL)
            cell.pack(side="left", padx=(0, u(6)))
            with self.lock:
                picture = ImageTk.PhotoImage(self.skin.icon("block:" + name, u(28)))
            sign = tk.Label(cell, image=picture, bg=PANEL, bd=0)
            sign.photo = picture
            sign.pack(side="left")
            Words(cell, self, str(many), MUTED, PANEL, max(1, self.px // 2) if many > 999 else self.px).pack(side="left")
            Tip(self, sign, self._block_name(name))

    def _block_name(self, name: str) -> str:
        table = self.words[self.language]
        for key in (f"block.minecraft.{name}", f"block.minecraft.iron_{name}"):
            if key in table:
                return table[key]
        return name.replace("_", " ")

    # -- drawing -----------------------------------------------------------
    def show(self, quick: bool = False):
        """Orders a picture of the structure as it is turned now."""
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 20 or h < 20:
            return
        if self.mesh is None:
            self.canvas.delete("all")
            self.canvas.create_image(w // 2, h // 2, image=self._empty())
            return
        self.serial += 1
        yaw, pitch, zoom = self.view
        self.orders.put((self.serial, self.mesh, w, h, yaw, pitch, zoom, quick))

    def _empty(self):
        self.empty_photo = ImageTk.PhotoImage(self.logo(self.u(160)))
        return self.empty_photo

    def _draw_orders(self):
        """The thread that draws; of several orders only the last one counts."""
        while True:
            order = self.orders.get()
            while not self.orders.empty():
                order = self.orders.get()
            serial, mesh, w, h, yaw, pitch, zoom, quick = order
            try:
                if quick:
                    picture = mesh.draw(w // 3, h // 3, yaw, pitch, zoom, back=(23, 26, 22, 255))
                    picture = picture.resize((w, h), Image.NEAREST)
                else:
                    picture = mesh.draw(w, h, yaw, pitch, zoom, smooth=2, back=(23, 26, 22, 255))
                self.answers.put(("drawn", serial, picture.convert("RGB"), quick))
            except Exception as error:     # noqa: BLE001 - shown in the window
                self.answers.put(("failed", str(error) or type(error).__name__))

    def _grab(self, event):
        self.held = (event.x, event.y)
        if self.mesh:
            self.canvas.configure(cursor=self.pointer("turn"))

    def _drag(self, event):
        if not self.mesh:
            return
        x, y = self.held
        self.held = (event.x, event.y)
        self.view[0] = (self.view[0] - (event.x - x) * .5) % 360
        self.view[1] = max(-20, min(89, self.view[1] + (event.y - y) * .4))
        self.show(quick=True)

    def _let_go(self, _event):
        if self.mesh:
            self.canvas.configure(cursor=self.pointer("look"))
            self.show()

    def _zoom(self, event):
        if self.mesh:
            self.view[2] = max(.6, min(6, self.view[2] * (1.15 if event.delta > 0 else 1 / 1.15)))
            self.show(quick=True)
            self._settle()
        return "break"

    def _settle(self):
        """A fine picture once nothing has moved for a moment."""
        if getattr(self, "settle_job", None):
            self.after_cancel(self.settle_job)
        self.settle_job = self.after(220, self.show)

    def _turn(self, degrees: int):
        self.view[0] = (self.view[0] + degrees) % 360
        self.show()

    def _reset_view(self):
        self.view = [YAW, PITCH, 1.0]
        if self.structure and self.layer is not None:
            self.layer = None
            self._set_layers()
            self._slice()
        self.show()

    def _layer(self, value: int):
        self.layer = None if value >= self.structure.size[1] else value - 1
        self._slice()
        self.show(quick=True)
        self._settle()

    def _slice(self):
        with self.lock:
            self.mesh = Mesh(self.assets, self.structure.scene(), self.structure.style, self.layer)

    # -- thumbnails --------------------------------------------------------
    def _make_thumbnails(self):
        """Small pictures of all buildings, kept on disk for the next time."""
        for code in LANGUAGES:
            self.words[code] = words(self.game, code)
        program = Path(sys.executable if getattr(sys, "frozen", False) else __file__)
        stamp = f"{program.stat().st_mtime_ns} {self.assets.jar} {self.px}"
        folder = app_data_dir() / "thumbnails" / hashlib.sha1(stamp.encode()).hexdigest()[:12]
        try:
            folder.mkdir(parents=True, exist_ok=True)
            for old in folder.parent.iterdir():            # those of an older program
                if old != folder:
                    for file in old.glob("*.png"):
                        file.unlink()
                    old.rmdir()
        except OSError:
            pass
        side = self.u(96)
        left = [k for k, kind in KINDS.items() if kind.group not in LIVING]
        while left:
            group = self.choices["group"]
            key = min(left, key=lambda k: k not in SHOWN.get(group, ORDER.get(group, ())))       # what can be seen now comes first
            left.remove(key)
            kind = KINDS[key]
            path = folder / f"{key}.png"
            try:
                picture = Image.open(path).convert("RGBA")
            except OSError:
                biome = kind.biomes[0] if kind.biomes else "plains"
                size = "small" if kind.group == "cities" or key in ("maze", "market", "farm", "graveyard", "camp", "garden") else "medium"
                s = generate(Config(kind=key, biome=biome, size=size, wear="new", cellar="no", gadget="no", stand="air" if key in HOVER else "ground"), 3)
                with self.lock:
                    mesh = Mesh(self.assets, s.scene(), s.style)
                picture = mesh.draw(side, side, YAW, PITCH, smooth=2)
                try:
                    picture.save(path)
                except OSError:
                    pass
            self.answers.put(("thumbnail", key, picture))

    # -- answers of the threads ----------------------------------------------
    def _poll(self):
        try:
            for _ in range(12):
                kind, *rest = self.answers.get_nowait()
                if kind == "made":
                    self._made(*rest)
                elif kind == "drawn":
                    serial, picture, quick = rest
                    if quick or serial == self.serial:
                        self.photo = ImageTk.PhotoImage(picture)
                        self.canvas.delete("all")
                        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
                elif kind == "thumbnail":
                    key, picture = rest
                    self.thumbnails[key] = picture
                    if ("kind", key) in self.buttons:
                        self.buttons["kind", key].show(picture)
                elif kind == "failed":
                    self._done()
                    self.fact.say(f"{self.tr('error')}: {rest[0]}"[:90], "#ff7060")
        except queue.Empty:
            pass
        self.after(15, self._poll)

    # -- saving ------------------------------------------------------------
    def _pick_world(self):
        known = self.settings.get("world")
        found = worlds(self.game)
        self.world = Path(known) if known and Path(known).is_dir() else found[0] if found else None

    def _world_name(self) -> str:
        name = self.world.name if self.world else self.tr("no_world")
        return name if len(name) <= 18 else name[:17] + "…"

    def _world_menu(self):
        menu = tk.Menu(self, tearoff=False, bg=PANEL, fg=TEXT, activebackground="#4c8a2c", activeforeground="white",
                       font=("Segoe UI", 11), bd=0, cursor=self.pointer("world"))
        for world in worlds(self.game)[:25]:
            menu.add_command(label=world.name, command=lambda w=world: self._set_world(w))
        menu.add_separator()
        menu.add_command(label=self.tr("other_folder"), command=self._other_folder)
        b = self.world_button
        menu.tk_popup(b.winfo_rootx(), b.winfo_rooty() - self.u(30))

    def _set_world(self, world: Path):
        self.world = world
        self.settings["world"] = str(world)
        self.remember()
        b = self.world_button
        b.words = self._world_name()
        b.wide = self.skin.text(b.words, scale=self.px).width + b.side + self.u(22)
        b.configure(width=b.wide)
        b.draw()

    def _other_folder(self):
        start = self.game / "saves" if self.game else Path.home()
        chosen = filedialog.askdirectory(initialdir=str(start), title=self.tr("no_world"))
        if chosen:
            self._set_world(Path(chosen))

    def save(self):
        if self.structure is None:
            return
        name = structure_name(self.name.get())
        if not name:
            Dialog(self, self.tr("error"), self.tr("bad_name"))
            return
        if self.world is None:
            self._other_folder()
            if self.world is None:
                return
        # A folder that is no world gets the bare file.
        folders = world_folders(self.world) if (self.world / "level.dat").is_file() else [self.world]
        parts = files(self.structure, name)
        old = any((f / f"{key}.nbt").exists() for f in folders for key in parts)
        if old:
            if not Dialog(self, name, self.tr("overwrite"), ask=True).answer:
                return
        try:
            for folder in folders:
                for key, data in parts.items():
                    path = folder / f"{key}.nbt"
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
        except OSError as error:
            Dialog(self, self.tr("error"), str(error))
            return
        self.name.set(name)
        where = KINDS[self.structure.config.kind].place
        since = needs(self.structure.config)
        hints = [self.tr("at_" + where) if where != "ground" else "", self.tr("needs").format(v=since) if since else "", self.tr("reload") if old else ""]
        Dialog(self, f"{self.tr('saved')}: {name}", "\n".join(h for h in hints if h),
               copy=((self.tr("at_once"), place_command(name, self.structure)), (self.tr("with_block"), give_command(name, self.structure))))

    # -- the bar above -----------------------------------------------------
    def _sound(self):
        self.settings["sound"] = on = not self.settings.get("sound", True)
        self.speaker.choose(on)
        self.click()
        self.remember()

    def _volume(self, value: int):
        self.settings.update(volume=value * 5, sound=value > 0)
        self.speaker.choose(value > 0)

    def _language(self, code: str):
        if code != self.language:
            self.language = code
            self.remember()
            self._build()
            self.after(50, self.show)

    def close(self):
        self.remember()
        self.destroy()


class Dialog(tk.Toplevel):
    """A message in the manner of the window; ``copy`` adds a command to take along."""

    def __init__(self, app: App, title: str, words_: str, ask: bool = False, copy: tuple = ()):
        super().__init__(app, bg=BG, cursor=app.pointer("arrow"))
        self.withdraw()
        self.app, self.answer, u = app, False, app.u
        self.title("MCgen")
        self.resizable(False, False)
        Words(self, app, title, GREEN if copy else GOLD).pack(anchor="w", padx=u(20), pady=(u(16), u(8)))
        for line in words_.split("\n") if words_ else ():
            Words(self, app, line).pack(anchor="w", padx=u(20), pady=u(1))
        for what, command in copy:
            Words(self, app, what, GOLD).pack(anchor="w", padx=u(20), pady=(u(12), u(4)))
            line = tk.Frame(self, bg=BG)
            line.pack(fill="x", padx=u(20))
            field = tk.Entry(line, bg="black", fg=GREEN, relief="flat", font=("Consolas", 10), readonlybackground="black", width=62,
                             highlightthickness=u(2), highlightbackground="#a0a0a0", cursor=app.pointer("write"))
            field.insert(0, command)
            field.configure(state="readonly")
            button = Button(line, app, None, max((app.tr("copy"), app.tr("copied")), key=len), "block:command_block[facing=up]", main=True, high=u(36), pointer="copy")
            button.words = app.tr("copy")
            button.draw()
            button.command = lambda b=button, c=command: self._take(b, c)
            button.pack(side="right", padx=(u(8), 0))
            field.pack(side="left", fill="x", expand=True, ipady=u(6))
        row = tk.Frame(self, bg=BG)
        row.pack(anchor="e", padx=u(20), pady=u(16))
        if ask:
            Button(row, app, lambda: self._end(True), app.tr("yes"), YES_NO["yes"], high=u(40)).pack(side="left", padx=(0, u(8)))
            Button(row, app, lambda: self._end(False), app.tr("no"), YES_NO["no"], high=u(40)).pack(side="left")
        else:
            Button(row, app, lambda: self._end(True), app.tr("close"), high=u(40)).pack(side="left")
        self.bind("<Escape>", lambda e: self._end(False))
        self.bind("<Return>", lambda e: self._end(True))
        self.update_idletasks()
        x = app.winfo_rootx() + (app.winfo_width() - self.winfo_reqwidth()) // 2
        y = app.winfo_rooty() + (app.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.transient(app)
        self.deiconify()
        dark_title(self)
        self.grab_set()
        self.focus_set()
        app.wait_window(self)

    def _take(self, button: Button, command: str):
        self.app.clipboard_clear()
        self.app.clipboard_append(command)
        button.words = self.app.tr("copied")
        button.draw()

    def _end(self, answer: bool):
        self.answer = answer
        self.destroy()
        return "break"


def main():
    if sys.platform == "win32":
        try:                               # sharp on screens of any density
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("mcgen")
        except (AttributeError, OSError):
            pass
    App().mainloop()


if __name__ == "__main__":
    main()
